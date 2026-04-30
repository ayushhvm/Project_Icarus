"""
tool1_ml/phase4_model.py — Modeling and Nested GridSearch.

Evaluates classifiers (Random Forest, XGBoost) using nested
StratifiedKFold cross-validation exclusively on the training data.
The best model is then evaluated on the holdout fold.
"""

import numpy as np
import pandas as pd
from loguru import logger
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from xgboost import XGBClassifier

from config.settings import RANDOM_STATE, RF_PARAM_GRID, XGB_PARAM_GRID


def run_model_fold(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_test: pd.DataFrame,
    y_test: np.ndarray,
    fold_idx: int,
    top_genes: list[str],
) -> dict:
    """
    Train and evaluate classifier for one LODO fold.

    GridSearch
    ----------
    Nested cross-validation using StratifiedKFold(n_splits=5) on training data ONLY.
    GridSearch is fit entirely within the training fold. Test data is never seen.

    Models evaluated: Random Forest, XGBoost.
    Selection criterion: macro-averaged F1.

    Returns
    -------
    dict with keys:
        fold_idx, donor_held_out, best_model_name, best_params,
        y_pred, y_true, macro_f1, per_class_f1,
        feature_importances (dict: gene → importance),
        n_test_samples
    """
    logger.debug("Starting Phase 4 Modeling for Fold {}", fold_idx)
    
    # 1. Inner CV strategy
    # Stratified K-fold ensures dose class distribution is preserved
    inner_cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    # 2. Define models
    # We must treat dose_gy as categorical/multiclass for classification.
    # XGBoost requires class labels to be 0..num_classes-1.
    # We will let scikit-learn handle label encoding implicitly in RF, but
    # for XGBoost we must map continuous dose values to integer labels.
    
    # To map labels cleanly:
    unique_doses = np.sort(np.unique(y_train))
    class_map = {d: i for i, d in enumerate(unique_doses)}
    inv_class_map = {i: d for i, d in enumerate(unique_doses)}
    
    y_train_mapped = np.array([class_map[y] for y in y_train])
    # The test set might not have all classes, but it will only have classes that exist in train
    y_test_mapped = np.array([class_map[y] for y in y_test])

    models = {
        "RandomForest": (
            RandomForestClassifier(random_state=RANDOM_STATE, class_weight="balanced"),
            RF_PARAM_GRID,
        ),
        "XGBoost": (
            XGBClassifier(
                random_state=RANDOM_STATE, 
                eval_metric="mlogloss", 
                use_label_encoder=False
            ),
            XGB_PARAM_GRID,
        ),
    }

    best_overall_model = None
    best_overall_score = -1
    best_overall_name = ""
    best_overall_params = {}

    # 3. Nested GridSearch ON TRAINING DATA ONLY
    for name, (estimator, param_grid) in models.items():
        logger.debug("  Running GridSearchCV for {}", name)
        
        # GridSearch sees ONLY X_train and y_train_mapped!
        # inner_cv splits X_train into train/val subsets inside the GridSearchCV.
        grid_search = GridSearchCV(
            estimator=estimator,
            param_grid=param_grid,
            cv=inner_cv,
            scoring="f1_macro",
            n_jobs=-1,
        )
        grid_search.fit(X_train, y_train_mapped)
        
        score = grid_search.best_score_
        logger.debug("    Best {} F1-macro (inner CV): {:.4f}", name, score)
        
        if score > best_overall_score:
            best_overall_score = score
            best_overall_model = grid_search.best_estimator_
            best_overall_name = name
            best_overall_params = grid_search.best_params_

    logger.info(
        "  Selected {} as best model with inner-CV F1 {:.4f}", 
        best_overall_name, best_overall_score
    )

    # 4. Evaluate on Test (Holdout) Fold
    y_pred_mapped = best_overall_model.predict(X_test)
    
    # Map back to raw dose values
    y_pred = np.array([inv_class_map[p] for p in y_pred_mapped])
    
    # Calculate Test Metrics treating continuous floats as strings
    y_test_str = y_test.astype(str)
    y_pred_str = y_pred.astype(str)
    macro_f1 = f1_score(y_test_str, y_pred_str, average="macro", zero_division=0)
    per_class_f1 = f1_score(y_test_str, y_pred_str, average=None, zero_division=0)

    # Calculate Feature Importances
    # Both RF and XGBoost expose feature_importances_
    importances = best_overall_model.feature_importances_
    feat_imp_dict = {
        gene: imp for gene, imp in zip(top_genes, importances) if imp > 0
    }

    # Package fold results
    fold_result = {
        "fold_idx": fold_idx,
        "best_model_name": best_overall_name,
        "best_params": best_overall_params,
        "fitted_model": best_overall_model,
        "top_genes": top_genes,
        "y_pred": y_pred.tolist(),
        "y_true": y_test.tolist(),
        "macro_f1": macro_f1,
        "per_class_f1": per_class_f1.tolist(),
        "feature_importances": feat_imp_dict,
        "n_test_samples": len(y_test)
    }

    return fold_result


def aggregate_fold_results(fold_results: list[dict]) -> dict:
    """
    Aggregate LODO fold results into final metrics.
    """
    logger.info("Aggregating results across {} folds", len(fold_results))
    
    all_y_true = []
    all_y_pred = []
    gene_votes = {}
    
    for res in fold_results:
        all_y_true.extend(res["y_true"])
        all_y_pred.extend(res["y_pred"])
        
        # Tally genes selected as important by the best model in each fold
        for gene in res["feature_importances"].keys():
            gene_votes[gene] = gene_votes.get(gene, 0) + 1

    # Overall metrics across all stitched predictions
    y_true_str = np.array(all_y_true).astype(str)
    y_pred_str = np.array(all_y_pred).astype(str)
    overall_macro_f1 = f1_score(y_true_str, y_pred_str, average="macro", zero_division=0)
    
    return {
        "fold_results": fold_results,
        "all_predictions": all_y_pred,
        "all_true_labels": all_y_true,
        "feature_votes": gene_votes,
        "overall_macro_f1": overall_macro_f1
    }
