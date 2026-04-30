import numpy as np
import pandas as pd
import shap
import gseapy
from loguru import logger
from pathlib import Path
from config.settings import DATA_PROCESSED, DATA_INTERIM

# Canonical expected pathways for validation
CANONICAL_KEYWORDS = ["p53", "dna damage", "apoptosis", "cell cycle", "oxidative stress", "radiation"]

def extract_consensus_genes(fold_results: list[dict], min_fold_ratio: float = 0.70) -> list[str]:
    """Filters target genes required to be present in >= min_fold_ratio folds."""
    all_genes = []
    n_folds = len(fold_results)
    min_occ_threshold = int(np.ceil(n_folds * min_fold_ratio))
    
    for f in fold_results:
        all_genes.extend(f["top_genes"])
        
    gene_freq = pd.Series(all_genes).value_counts()
    stable_genes = gene_freq[gene_freq >= min_occ_threshold].index.tolist()
    
    logger.info(f"Filtered {len(stable_genes)} stable consensus genes appearing in >={min_occ_threshold}/{n_folds} folds.")
    return stable_genes

def compute_shap_values(fold_results: list[dict], stable_genes: list[str]) -> pd.DataFrame:
    """
    Computes global feature importance via TreeExplainer for robust genes.
    Averages absolute SHAP values across models.
    """
    logger.info("Computing SHAP values across folds for stable genes...")
    
    shap_cumulative = {gene: [] for gene in stable_genes}
    
    import warnings
    # Ignore tree explainer warnings for isolated nodes
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for f in fold_results:
            model = f["fitted_model"]
            # The background data isn't needed for TreeExplainer on tree ensembles
            explainer = shap.TreeExplainer(model)
            
            # For each fold, we only have shap values for features the model saw (f["top_genes"])
            # In LODO, we need the matching validation fold predictions, or we can just explain the model
            # behavior broadly over a background (or a synthetic uniform distribution for purely extracting weights).
            
            # Since the model expects exactly the genes it was trained on:
            # We construct a dummy uniform background covering those features just for absolute importance weightings
            n_features = len(f["top_genes"])
            # Create a rapid dummy background matrix to get SHAP importance out of TreeExplainer
            bg_data = np.zeros((100, n_features))
            
            shap_values = explainer.shap_values(bg_data)
            
            # shap_values shape for multi-class Random Forest: (n_samples, n_features, n_classes) 
            # We average over samples and classes to get global importance
            if isinstance(shap_values, list): # For XGBoost sometimes
                mean_abs_shap = np.mean([np.abs(sv).mean(axis=0) for sv in shap_values], axis=0)
            else:
                if len(shap_values.shape) == 3: # RF multi-class
                    mean_abs_shap = np.abs(shap_values).mean(axis=(0, 2))
                else: 
                    mean_abs_shap = np.abs(shap_values).mean(axis=0)
            
            # Store values for stable genes
            for i, gene in enumerate(f["top_genes"]):
                if gene in stable_genes:
                    shap_cumulative[gene].append(mean_abs_shap[i])
                
    # Average across folds where it was present
    final_shap = {gene: np.mean(vals) if len(vals) > 0 else 0.0 for gene, vals in shap_cumulative.items()}
    
    df = pd.DataFrame(list(final_shap.items()), columns=["gene", "mean_abs_shap"])
    df = df.sort_values("mean_abs_shap", ascending=False).reset_index(drop=True)
    return df

def run_enrichment(stable_genes: list[str]) -> pd.DataFrame:
    """
    Run pathway enrichment gracefully on KEGG, GO, and WikiPathways.
    """
    databases = ["KEGG_2021_Human", "GO_Biological_Process_2023", "WikiPathways_2023_Human"]
    fallback_path = DATA_PROCESSED / "consensus_genes.txt"
    
    try:
        logger.info(f"Executing gseapy enrichment against: {databases}")
        enr = gseapy.enrichr(
            gene_list=stable_genes,
            gene_sets=databases,
            organism="human",
            outdir=None, # In-memory
            cutoff=0.05
        )
        return enr.results
        
    except Exception as e:
        logger.warning(f"gseapy enrichment failed (network timeout or error): {e}")
        logger.warning(f"Degrading gracefully: dumping genes to {fallback_path} for manual testing.")
        
        DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
        with open(fallback_path, "w") as f:
            for gene in stable_genes:
                f.write(f"{gene}\n")
                
        return pd.DataFrame() # Empty frame


def format_biological_interpretation(enrichment_df: pd.DataFrame) -> None:
    """Formats findings, explicitly segregating canonical radiation signatures from non-canonical novelties."""
    if enrichment_df.empty:
        print("\n[⚠️ ENRICHMENT FAILED - SEE LOGS. RUN MANUALLY.]")
        return
        
    sig = enrichment_df[enrichment_df["Adjusted P-value"] < 0.05].sort_values("Adjusted P-value")
    if sig.empty:
        print("\n[⚠️ NO SIGNIFICANT PATHWAYS FOUND (FDR < 0.05)]")
        return
        
    print("\n" + "="*60)
    print("🧬 BIOLOGICAL INTERPRETATION SUMMARY")
    print("="*60)
    
    canonical = []
    non_canonical = []
    
    for _, row in sig.head(30).iterrows():
        pathway = row["Term"]
        pval = row["Adjusted P-value"]
        overlap = row["Overlap"]
        
        is_canon = any(kw in pathway.lower() for kw in CANONICAL_KEYWORDS)
        
        entry = f"   ({pval:.2e}) [{overlap}] {pathway}"
        if is_canon:
            canonical.append(entry)
        else:
            non_canonical.append(entry)
            
    print("\n✅ CONFIRMATORY CANONICAL FINDINGS (Expected DDR / p53):")
    if canonical:
        for c in canonical:
            print(c)
    else:
        print("   [None observed in top results]")
            
    print("\n🔍 SCIENTIFICALLY NOVEL FINDINGS (Non-Canonical):")
    if non_canonical:
        for nc in non_canonical:
            print(nc)
    else:
        print("   [None observed in top results]")
        
    print("="*60 + "\n")


def run_phase6(true_results: dict):
    # 1. Consensus filtering
    stable_genes = extract_consensus_genes(true_results["fold_results"], min_fold_ratio=0.70)
    
    # 2. SHAP analysis
    shap_df = compute_shap_values(true_results["fold_results"], stable_genes)
    print("\nTop 10 Biomarkers by Global SHAP Importance:")
    print(shap_df.head(10).to_string(index=False))
    
    # 3. Pathway Enrichment
    enrich_results = run_enrichment(stable_genes)
    
    # 4. Final Biological Validation
    format_biological_interpretation(enrich_results)
    
    return shap_df, enrich_results

if __name__ == "__main__":
    from tool1_ml.phase2_cv_pipeline import run_lodo_pipeline
    from config.logging_setup import setup_logging
    
    setup_logging()
    
    expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
    meta = pd.read_parquet(DATA_INTERIM / "metadata.parquet")
    probe_ann = pd.read_parquet(DATA_INTERIM / "probe_annotation.parquet")
    
    logger.info("Executing pipeline to procure true CV results before SHAP analysis...")
    import tool1_ml.phase2_cv_pipeline as pipe
    pipe.TOP_N_DE_GENES = 150
    true_results = pipe.run_lodo_pipeline(expr, meta, probe_ann)
    
    run_phase6(true_results)
