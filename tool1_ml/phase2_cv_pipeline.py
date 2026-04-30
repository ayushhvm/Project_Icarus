"""
tool1_ml/phase2_cv_pipeline.py — Master orchestrator for the CV pipeline.

 Phase 2 implements the Leave-One-Donor-Out (LODO) loop up to the preprocessing step.
 Later phases will natively inject DE (Phase 3) and Modeling (Phase 4) into this loop.
"""

from pathlib import Path
import pandas as pd
from loguru import logger

from config.settings import DATA_INTERIM, N_FOLDS, MISSING_PROBE_THRESHOLD, KNN_K, TOP_N_DE_GENES
from config.logging_setup import setup_logging
from tool1_ml.phase2_preprocess import preprocess_fold
from tool1_ml.phase3_de import run_de_fold
from tool1_ml.phase4_model import run_model_fold, aggregate_fold_results
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report
import json


def run_lodo_pipeline(
    expr: pd.DataFrame, meta: pd.DataFrame, probe_annotation: pd.DataFrame
) -> list[dict]:
    """
    Execute the Leave-One-Donor-Out CV pipeline.
    Currently implements Phase 2 (Preprocessing) only.
    """
    donors = meta["donor_id"].unique()
    
    # Due to reps being split by gender/age mismatch across timepoints,
    # we might have more than N_DONORS. The spec says LODO folds = N_FOLDS.
    # Our donor_id resolution may output e.g. 10 donors from 5 reps.
    # We will hold out one `donor_id` per fold.
    n_folds = len(donors)
    logger.info("Starting LODO CV pipeline with {} folds", n_folds)

    fold_results = []

    for fold_idx, held_out_donor in enumerate(donors, start=1):
        logger.info("FOLD {}/{} — holding out: {}", fold_idx, n_folds, held_out_donor)

        train_mask = meta["donor_id"] != held_out_donor
        test_mask = meta["donor_id"] == held_out_donor

        # Expression matrix is (probes, samples)
        # Select columns using boolean mask
        train_cols = meta.loc[train_mask, "gsm"].tolist()
        test_cols = meta.loc[test_mask, "gsm"].tolist()
        
        X_train_raw = expr[train_cols]
        X_test_raw = expr[test_cols]
        y_train = meta.loc[train_mask, "dose_gy"].values
        y_test = meta.loc[test_mask, "dose_gy"].values

        # Phase 2: Preprocess (fold-aware)
        X_train_pp, X_test_pp = preprocess_fold(
            X_train_raw, X_test_raw, 
            probe_annotation=probe_annotation,
            missing_threshold=MISSING_PROBE_THRESHOLD,
            knn_k=KNN_K
        )
        
        logger.info(
            "  Fold {} preprocessing complete. "
            "Train shape: {}, Test shape: {}",
            fold_idx, X_train_pp.shape, X_test_pp.shape
        )
        
        # Phase 3: Differential Expression (fold-aware)
        de_results = run_de_fold(X_train_pp, y_train, meta.loc[train_mask])
        top_genes = de_results.head(TOP_N_DE_GENES)["gene"].tolist()
        
        X_train_feat = X_train_pp.loc[top_genes].T  # samples × genes
        X_test_feat  = X_test_pp.loc[top_genes].T
        
        logger.info(
            "  Fold {} DE complete. Selected {} top genes. Train feat shape: {}, Test feat shape: {}",
            fold_idx, len(top_genes), X_train_feat.shape, X_test_feat.shape
        )

        # Phase 4: Model + nested GridSearch
        fold_result = run_model_fold(
            X_train=X_train_feat, y_train=y_train,
            X_test=X_test_feat,   y_test=y_test,
            fold_idx=fold_idx,
            top_genes=top_genes,
        )
        fold_results.append(fold_result)
        logger.info("  Fold {} F1-macro (Holdout): {:.4f}", fold_idx, fold_result["macro_f1"])

    logger.info("Phase 2-4 CV pipeline complete.")
    return aggregate_fold_results(fold_results)

if __name__ == "__main__":
    setup_logging()
    
    expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
    meta = pd.read_parquet(DATA_INTERIM / "metadata.parquet")
    probe_ann = pd.read_parquet(DATA_INTERIM / "probe_annotation.parquet")
    
    results = run_lodo_pipeline(expr, meta, probe_ann)
    
    # Extract requested metrics
    f1_scores = [f["macro_f1"] for f in results["fold_results"]]
    mean_f1 = np.mean(f1_scores)
    std_f1 = np.std(f1_scores)
    
    models_chosen = [f["best_model_name"] for f in results["fold_results"]]
    model_freq = {m: models_chosen.count(m) for m in set(models_chosen)}
    
    y_true = np.array(results["all_true_labels"]).astype(str)
    y_pred = np.array(results["all_predictions"]).astype(str)
    
    unique_labels = np.sort(np.unique(y_true))
    cm = confusion_matrix(y_true, y_pred, labels=unique_labels)
    
    print("\n" + "="*50)
    print("🚀 LODO PIPELINE RESULTS (Phases 1-4)")
    print("="*50)
    print(f"Per-fold F1 scores: {[round(x, 4) for x in f1_scores]}")
    print(f"Mean ± Std F1:      {mean_f1:.4f} ± {std_f1:.4f}")
    print(f"Best Model Freq:    {model_freq}")
    print("\nConfusion Matrix (Rows=True, Cols=Pred):")
    print(f"Labels: {unique_labels}")
    print(cm)
    print("\nClassification Report:")
    print(classification_report(y_true, y_pred))
    print("="*50 + "\n")
