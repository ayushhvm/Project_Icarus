"""
tool1_ml/phase2_preprocess.py — Fold-aware preprocessing for gene expression data.

All stateful transformations (missing probe filtering, imputation, normalization)
MUST be fit entirely on the training split to prevent data leakage.
"""

import numpy as np
import pandas as pd
from loguru import logger
from sklearn.impute import KNNImputer
from sklearn.preprocessing import QuantileTransformer


def preprocess_fold(
    X_train_raw: pd.DataFrame,
    X_test_raw: pd.DataFrame,
    probe_annotation: pd.DataFrame,
    missing_threshold: float,
    knn_k: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Full preprocessing pipeline for one CV fold.

    Parameters
    ----------
    X_train_raw : pd.DataFrame
        Shape (n_probes, n_train_samples).
    X_test_raw : pd.DataFrame
        Shape (n_probes, n_test_samples).
    probe_annotation : pd.DataFrame
        Columns: probe_id, gene_symbol.
    missing_threshold : float
        Drop probes with > this fraction of NaNs in the train set.
    knn_k : int
        Number of neighbors for KNN imputation.

    Returns
    -------
    X_train_pp : pd.DataFrame
        Shape (n_genes, n_train_samples).
    X_test_pp : pd.DataFrame
        Shape (n_genes, n_test_samples).
    """
    logger.debug("Starting fold preprocessing — train shape {}, test shape {}", X_train_raw.shape, X_test_raw.shape)

    # 1. Filter probes based on missingness IN TRAIN SET
    missing_frac = X_train_raw.isna().mean(axis=1)
    keep_probes = missing_frac[missing_frac <= missing_threshold].index

    X_train = X_train_raw.loc[keep_probes]
    X_test = X_test_raw.loc[keep_probes]
    
    logger.debug("Dropped {} probes exceeding {} missing rate", len(missing_frac) - len(keep_probes), missing_threshold)

    # Scikit-learn expects (n_samples, n_features)
    X_train_t = X_train.T
    X_test_t = X_test.T

    # 2. KNN Imputation
    imputer = KNNImputer(n_neighbors=knn_k)
    # Fit on train, transform both
    X_train_imp = pd.DataFrame(
        imputer.fit_transform(X_train_t),
        index=X_train_t.index,
        columns=X_train_t.columns,
    )
    X_test_imp = pd.DataFrame(
        imputer.transform(X_test_t),
        index=X_test_t.index,
        columns=X_test_t.columns,
    )

    # 3. Quantile Normalization (approximating limma normalizeBetweenArrays)
    # Fit QuantileTransformer per feature to a normal distribution on train set
    n_quantiles = min(1000, X_train_imp.shape[0])
    qt = QuantileTransformer(n_quantiles=n_quantiles, output_distribution="normal", random_state=42)
    X_train_norm = pd.DataFrame(
        qt.fit_transform(X_train_imp),
        index=X_train_imp.index,
        columns=X_train_imp.columns,
    )
    X_test_norm = pd.DataFrame(
        qt.transform(X_test_imp),
        index=X_test_imp.index,
        columns=X_test_imp.columns,
    )

    # Transpose back to (n_probes, n_samples)
    X_train_norm = X_train_norm.T
    X_test_norm = X_test_norm.T

    # 4. Probe-to-Gene Aggregation
    X_train_pp = _aggregate_probes_to_genes(X_train_norm, probe_annotation)
    X_test_pp = _aggregate_probes_to_genes(X_test_norm, probe_annotation)

    logger.debug("Preprocessing complete — output shape: train {}, test {}", X_train_pp.shape, X_test_pp.shape)
    
    return X_train_pp, X_test_pp


def _aggregate_probes_to_genes(
    expr: pd.DataFrame, probe_annotation: pd.DataFrame
) -> pd.DataFrame:
    """
    Map probe IDs to gene symbols and take the median expression for multi-probe genes.
    Drops probes with NaN gene symbols.
    """
    # Merge expression with annotation
    merged = expr.merge(
        probe_annotation, left_index=True, right_on="probe_id", how="inner"
    )
    
    # Drop rows without a gene symbol
    merged = merged.dropna(subset=["gene_symbol"])
    
    # Group by gene symbol and take the median across samples
    aggregated = merged.groupby("gene_symbol").median(numeric_only=True)
    
    return aggregated
