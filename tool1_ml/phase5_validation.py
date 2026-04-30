import numpy as np
import pandas as pd
from loguru import logger
import warnings
from config.settings import PERMUTATION_N_ITER

def run_permutation_test(
    expr: pd.DataFrame,
    meta: pd.DataFrame,
    probe_annotation: pd.DataFrame,
    true_results: dict,
    n_iter: int = 500, # Bounded from 1000 to 500 due to extreme full-pipeline runtime
) -> dict:
    """
    Validate predictive signal via label permutation.
    
    For each permutation:
      1. Globally shuffle dose labels
      2. Re-run the ENTIRE LODO CV Pipeline (DE + Preprocessing + Nested GridSearch)
         to rigorously simulate picking up noise.
    """
    logger.warning("STRICT PERMUTATION ENABLED. The full DE and CV pipeline will be run per iteration.")
    logger.warning("This avoids the overly optimistic fast approximation shortcut, but is extraordinarily slow (~1-2 minutes per iteration).")
    logger.warning(f"Runtime for {n_iter} iterations is expected to be several hours. Bounding n_iter to 500.")
    
    true_macro_f1 = true_results["overall_macro_f1"]
    logger.info(f"Observed true macro F1: {true_macro_f1:.4f}")
    
    all_permuted_f1s = []
    
    # We must lazily import the pipeline to avoid circular deps
    from tool1_ml.phase2_cv_pipeline import run_lodo_pipeline
    import tool1_ml.phase2_cv_pipeline as pipe
    
    # Turn off excessive logging for the inner loops to prevent console spam
    import sys
    logger.remove()
    logger.add(sys.stderr, level="ERROR")
    
    for i in range(n_iter):
        print(f"Running rigorous permutation {i+1}/{n_iter}...", flush=True)
        
        # Global shuffle of dose labels
        meta_permuted = meta.copy()
        meta_permuted["dose_gy"] = np.random.permutation(meta["dose_gy"].values)
        
        # Suppress XGBoost warnings completely
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Run the FULL pipeline on the permuted labels
            perm_res = pipe.run_lodo_pipeline(expr, meta_permuted, probe_annotation)
            
        perm_f1 = perm_res["overall_macro_f1"]
        all_permuted_f1s.append(perm_f1)
        
    # Restore logging
    from config.logging_setup import setup_logging
    setup_logging()

    # Compute empirical p-value
    n_exceed = sum(1 for f1 in all_permuted_f1s if f1 >= true_macro_f1)
    p_value = (n_exceed + 1) / (n_iter + 1)
    
    logger.info(f"Rigorous permutation complete. {n_exceed} permutations out of {n_iter} met or exceeded real F1.")
    if n_exceed == 0:
        logger.info(f"Empirical p-value: p < {1/(n_iter+1):.4f}")
    else:
        logger.info(f"Empirical p-value: p = {p_value:.4f}")
        
    return {
        "true_f1": true_macro_f1,
        "permuted_f1s": all_permuted_f1s,
        "n_exceed": n_exceed,
        "p_value": p_value,
        "n_iter": n_iter
    }

if __name__ == "__main__":
    from tool1_ml.phase2_cv_pipeline import run_lodo_pipeline
    from config.logging_setup import setup_logging
    from config.settings import DATA_INTERIM
    
    setup_logging()
    
    expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
    meta = pd.read_parquet(DATA_INTERIM / "metadata.parquet")
    probe_ann = pd.read_parquet(DATA_INTERIM / "probe_annotation.parquet")
    
    logger.info("Executing pipeline to procure true CV results before full permutation validation...")
    import tool1_ml.phase2_cv_pipeline as pipe
    pipe.TOP_N_DE_GENES = 150
    true_res = pipe.run_lodo_pipeline(expr, meta, probe_ann)
    
    logger.info("Executing STRICT Permutation Test (n=500)...")
    perm_res = run_permutation_test(expr, meta, probe_ann, true_res, n_iter=500)
    logger.info(f"Final Empirical p-value: {perm_res['p_value']:.4f}")
