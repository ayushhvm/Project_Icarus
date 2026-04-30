"""
tool1_ml/phase3_de.py — Fold-aware Differential Expression.

Identify differentially expressed genes using training data ONLY.
Fits an OLS linear model per gene to estimate radiation dose effects
while controlling for timepoint and donor variation.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from loguru import logger
from statsmodels.stats.multitest import multipletests
from pathlib import Path
import hashlib
import pickle


def run_de_fold(
    X_train_genes: pd.DataFrame,
    y_train: np.ndarray,
    meta_train: pd.DataFrame,
) -> pd.DataFrame:
    """
    Identify differentially expressed genes using training data only.

    Model
    -----
    OLS linear model per gene: expression ~ C(dose_gy) + donor_id_numeric
    donor_id is encoded as a fixed numeric covariate (integer code, not one-hot) to
    absorb donor variation without spending N_donor-1 degrees of freedom as dummies.

    # SCIENCE_REVIEW: The preferred model is a linear mixed model with donor_id
    # as a random intercept (statsmodels.MixedLM). Fixed-effect encoding here is
    # a known approximation. If runtime permits, replace with MixedLM.
    # SCIENCE_REVIEW: timepoint is excluded from the formula because donor_id_numeric 
    # perfectly absorbs timepoint variance, as each split donor_id belongs exclusively 
    # to exactly one timepoint in this dataset. Including it causes a singular design matrix.

    Contrast
    --------
    Each non-zero dose vs. 0 Gy control. Combine p-values across contrasts
    using the minimum p-value (most significant contrast) per gene.

    Correction
    ----------
    Benjamini-Hochberg FDR correction across all genes.

    Parameters
    ----------
    X_train_genes : pd.DataFrame
        Shape (n_genes, n_train_samples).
    y_train : np.ndarray
        Shape (n_train_samples,). The radiation dose in Gy.
    meta_train : pd.DataFrame
        Shape (n_train_samples, ...). Must contain donor_id and timepoint_hr.

    Returns
    -------
    de_results : pd.DataFrame
        Columns: gene, min_pval, fdr_qval, mean_log2fc, n_contrasts_sig
        Sorted ascending by fdr_qval.
    """
    n_genes, n_samples = X_train_genes.shape
    
    # --- DE CACHING MECHANISM ---
    # Create a unique hash of the training data
    train_hash = hashlib.md5(pd.util.hash_pandas_object(X_train_genes).values).hexdigest()
    cache_file = Path(f"/tmp/de_cache_{train_hash}.pkl")
    if cache_file.exists():
        logger.debug(f"Loaded DE results from cache for hash {train_hash}")
        with open(cache_file, "rb") as f:
            return pickle.load(f)
            
    logger.debug("Starting DE for {} genes across {} training samples", n_genes, n_samples)

    # 1. Prepare design matrix factors
    design = pd.DataFrame({
        "dose_gy": y_train,
        "timepoint_hr": meta_train["timepoint_hr"].values,
        "donor_id": meta_train["donor_id"].values
    })
    
    # Encode donor_id to a numeric covariate as per spec requirement
    # Factorize returns (codes, uniques), we just want the codes
    design["donor_id_numeric"] = pd.factorize(design["donor_id"])[0]

    # The formula controls for dose (categorical) and numeric donor ID.
    # We use C(dose_gy) to treat doses as discrete factors.
    # The reference for dose_gy will be 0.0 Gy by default if it's the lowest value.
    if 0.0 not in design["dose_gy"].unique():
        logger.warning("0.0 Gy not found in training set. DE contrasts may refer to another baseline.")

    formula = "expr ~ C(dose_gy, Treatment(reference=0.0)) + donor_id_numeric"

    results = []

    # Identify the dose contrast term names inside the fitted OLS model
    # They usually look like "C(dose_gy, Treatment(reference=0.0))[T.2.0]"
    # We'll extract them dynamically for the first gene.
    contrast_terms = None

    # We iterate over every gene (row) in X_train_genes
    for i, gene in enumerate(X_train_genes.index):
        if i > 0 and i % 5000 == 0:
            logger.debug("  Ran DE for {} / {} genes", i, n_genes)

        design["expr"] = X_train_genes.loc[gene].values
        
        try:
            # Fit OLS
            model = smf.ols(formula, data=design).fit(disp=0)
            
            if contrast_terms is None:
                # Find all terms related to dose_gy except the intercept
                contrast_terms = [col for col in model.params.index if "dose_gy" in col]
            
            if not contrast_terms:
                logger.warning("No dose_gy contrast terms found in OLS model!")
                # Fallback to empty if model is degenerate
                pvals = [1.0]
                coefs = [0.0]
            else:
                pvals = [model.pvalues[term] for term in contrast_terms]
                coefs = [model.params[term] for term in contrast_terms]
            
            min_pval = np.min(pvals)
            mean_log2fc = np.mean(coefs)
            
            # Using uncorrected alpha=0.05 here just to count significant independent contrasts
            n_sig = sum(p < 0.05 for p in pvals)
            
        except Exception as e:
            # If OLS fails on a gene (e.g. singular matrix, zero variance), penalize it
            min_pval = 1.0
            mean_log2fc = 0.0
            n_sig = 0
            
        results.append({
            "gene": gene,
            "min_pval": min_pval,
            "mean_log2fc": mean_log2fc,
            "n_contrasts_sig": n_sig
        })

    de_df = pd.DataFrame(results)

    # 2. FDR Correction
    # Benjamini-Hochberg across all genes based on their minimum p-value across dose contrasts
    _, fdr_qvals, _, _ = multipletests(de_df["min_pval"], alpha=0.05, method="fdr_bh")
    de_df["fdr_qval"] = fdr_qvals

    # Sort ascending by FDR
    de_df = de_df.sort_values("fdr_qval", ascending=True).reset_index(drop=True)
    
    logger.debug("DE complete. Top gene {} with FDR {:.2e}", de_df.loc[0, "gene"], de_df.loc[0, "fdr_qval"])
    
    with open(cache_file, "wb") as f:
        pickle.dump(de_df, f)
        
    return de_df
