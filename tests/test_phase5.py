import pandas as pd
from tool1_ml.phase5_validation import run_permutation_test

def test_permutation_test_runs(synthetic_expr, synthetic_meta, synthetic_probe_annotation):
    from sklearn.ensemble import RandomForestClassifier
    import numpy as np

    # Generate a dummy true_results object
    best_model = RandomForestClassifier(n_estimators=10, random_state=42)
    top_genes = synthetic_probe_annotation["gene_symbol"].dropna().unique()[:3]
    
    dummy_fold_results = []
    for d in synthetic_meta["donor_id"].unique():
        dummy_fold_results.append({
            "held_out_donor": d,
            "top_genes": top_genes,
            "best_model_name": "RandomForest",
            "best_params": {"n_estimators": 10, "random_state": 42}
        })
        
    true_res = {
        "fold_results": dummy_fold_results,
        "overall_macro_f1": 0.50
    }
    
    # Run permutation
    perm_res = run_permutation_test(
        synthetic_expr, synthetic_meta, synthetic_probe_annotation,
        true_results=true_res,
        n_iter=2
    )
    
    assert "p_value" in perm_res
    assert "permuted_f1s" in perm_res
    assert len(perm_res["permuted_f1s"]) == 2
    assert 0.0 <= perm_res["p_value"] <= 1.0
