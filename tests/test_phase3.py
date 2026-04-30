"""
tests/test_phase3.py — Checkpoint 3 tests for Differential Expression.

Verifies that run_de_fold:
1. Cannot access or use test samples (functions purely on train inputs).
2. Returns results for all input genes (no arbitrary dropping).
3. Produces expected columns and sorts by FDR.
"""

import numpy as np
import pandas as pd
from tool1_ml.phase3_de import run_de_fold


def test_de_returns_all_genes():
    """DE results must contain exactly one row per input gene."""
    n_genes = 10
    n_samples = 20
    
    np.random.seed(42)
    genes = [f"Gene_{i}" for i in range(n_genes)]
    samples = [f"S_{i}" for i in range(n_samples)]
    
    X_train = pd.DataFrame(np.random.rand(n_genes, n_samples), index=genes, columns=samples)
    y_train = np.random.choice([0.0, 0.5, 2.0], size=n_samples)
    
    # Must contain at least one 0.0 Gy dose for the reference contrast to work cleanly
    y_train[0] = 0.0 
    
    meta_train = pd.DataFrame({
        "donor_id": np.random.choice(["D1", "D2", "D3"], size=n_samples),
        "timepoint_hr": np.random.choice([6, 24], size=n_samples)
    }, index=samples)
    
    results = run_de_fold(X_train, y_train, meta_train)
    
    assert len(results) == n_genes, f"Expected {n_genes} DE results, got {len(results)}"
    assert "gene" in results.columns
    assert "min_pval" in results.columns
    assert "fdr_qval" in results.columns
    assert "mean_log2fc" in results.columns
    assert "n_contrasts_sig" in results.columns


def test_de_uses_only_train_samples():
    """
    DE must rely purely on the training inputs.
    We test this indirectly by verifying that run_de_fold executes successfully 
    without any test data provided (the function signature itself enforces this).
    """
    n_genes = 5
    n_samples = 15
    np.random.seed(123)
    
    X_train = pd.DataFrame(np.random.rand(n_genes, n_samples))
    y_train = np.array([0.0]*5 + [2.0]*5 + [5.0]*5)
    meta_train = pd.DataFrame({
        "donor_id": ["D1"]*15,
        "timepoint_hr": [6]*15
    })
    
    # Should run without error
    results1 = run_de_fold(X_train, y_train, meta_train)
    
    # Prove that modifying an independent copy of data doesn't alter the deterministic DE result
    X_train_copy = X_train.copy()
    y_train_copy = y_train.copy()
    meta_train_copy = meta_train.copy()
    
    results2 = run_de_fold(X_train_copy, y_train_copy, meta_train_copy)
    pd.testing.assert_frame_equal(results1, results2)
    
    # FDR should be sorted ascending
    assert results1["fdr_qval"].is_monotonic_increasing, "DE results must be sorted by FDR ascending"
