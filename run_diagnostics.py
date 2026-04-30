import numpy as np
import pandas as pd
from config.settings import DATA_INTERIM, N_FOLDS, MISSING_PROBE_THRESHOLD, KNN_K
from tool1_ml.phase2_preprocess import preprocess_fold
from tool1_ml.phase3_de import run_de_fold

def run_diagnostics():
    expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
    meta = pd.read_parquet(DATA_INTERIM / "metadata.parquet")
    probe_ann = pd.read_parquet(DATA_INTERIM / "probe_annotation.parquet")
    
    donors = meta["donor_id"].unique()
    
    print("="*60)
    print("DIAGNOSTICS REPORT")
    print("="*60)
    
    # 1. Class Distribution
    print("1. Training Set Class Distribution per Fold:")
    for fold_idx, held_out in enumerate(donors, 1):
        train_mask = meta["donor_id"] != held_out
        y_train = meta.loc[train_mask, "dose_gy"].values
        counts = {dose: list(y_train).count(dose) for dose in np.unique(y_train)}
        print(f"   Fold {fold_idx:2d} ({held_out}): {counts}")
        
    print("\n" + "="*60)
    
    # Run DE analysis to answer Q2, Q3, Q4
    # To save time, we won't run all 10 folds for DE. We need:
    # - Average genes surviving FDR < 0.05 (maybe sample 3 folds)
    # - Fold 9 top 5 genes
    # - One fold with relaxed FDR = 0.20
    
    target_folds = [0, 8] # Fold 1 (idx 0), Fold 9 (idx 8)
    
    total_fdr_05 = []
    
    for i in target_folds:
        held_out = donors[i]
        train_mask = meta["donor_id"] != held_out
        test_mask = meta["donor_id"] == held_out
        
        train_cols = meta.loc[train_mask, "gsm"].tolist()
        test_cols = meta.loc[test_mask, "gsm"].tolist()
        
        X_train_raw = expr[train_cols]
        X_test_raw = expr[test_cols]
        y_train = meta.loc[train_mask, "dose_gy"].values
        
        X_train_pp, _ = preprocess_fold(
            X_train_raw, X_test_raw, 
            probe_annotation=probe_ann,
            missing_threshold=0.30,
            knn_k=5
        )
        
        de_results = run_de_fold(X_train_pp, y_train, meta.loc[train_mask])
        
        n_survive = sum(de_results["fdr_qval"] < 0.05)
        total_fdr_05.append(n_survive)
        
        if i == 8: # Fold 9
            print(f"2. Top 5 DE genes in Fold 9 (Held out: {held_out}):")
            print(de_results.head(5)[["gene", "min_pval", "fdr_qval"]])
            
        if i == 0: # Fold 1
            print(f"\n3. Fold 1: Genes surviving FDR < 0.05: {n_survive}")
            
            print(f"\n4. Fold 1: Top 10 genes (relaxing FDR <= 0.20):")
            relaxed = de_results[de_results["fdr_qval"] <= 0.20]
            print(f"   Total surviving FDR <= 0.20: {len(relaxed)}")
            print(de_results.head(10)[["gene", "min_pval", "fdr_qval"]])
            
            # Check for specific biological markers
            markers = ["TP53", "CDKN1A", "GADD45A", "FDXR", "DDB2", "BBC3"]
            found = de_results[de_results["gene"].isin(markers)].sort_values("fdr_qval")
            print("\n   Known Radiation Markers in Fold 1:")
            if len(found) > 0:
                print(found[["gene", "min_pval", "fdr_qval"]].head(10))
            else:
                print("   None of the markers mapped to the dataset!")
                
    print("\n" + "="*60)
    print(f"Average genes surviving FDR < 0.05 across sampled folds: {np.mean(total_fdr_05)}")

if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore")
    from loguru import logger
    logger.remove() # Silence normal logs for cleaner output
    run_diagnostics()
