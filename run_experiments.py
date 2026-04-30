import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

from config.settings import DATA_INTERIM
from tool1_ml.phase2_cv_pipeline import run_lodo_pipeline
from config.logging_setup import setup_logging
from sklearn.metrics import f1_score

# Silence standard logs for cleaner output
from loguru import logger
logger.remove()

expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
meta = pd.read_parquet(DATA_INTERIM / "metadata.parquet")
probe_ann = pd.read_parquet(DATA_INTERIM / "probe_annotation.parquet")

def evaluate_pipeline(top_n):
    # Patch the constant directly in the pipeline module
    import tool1_ml.phase2_cv_pipeline as pipe
    pipe.TOP_N_DE_GENES = top_n
    
    print(f"\n--- RUNNING PIPELINE WITH TOP {top_n} GENES ---")
    results = pipe.run_lodo_pipeline(expr, meta, probe_ann)
    mean_f1 = np.mean([f["macro_f1"] for f in results["fold_results"]])
    std_f1 = np.std([f["macro_f1"] for f in results["fold_results"]])
    print(f"Mean ± Std F1: {mean_f1:.4f} ± {std_f1:.4f}")
    return results

# 1. Re-run quickly with 100 to get base predictions for the 4-class experiment
# (DE is now cached, so this takes ~10 seconds for model fitting)
res_100 = evaluate_pipeline(100)

# 2. Experiment with 150 genes
res_150 = evaluate_pipeline(150)

# 3. Experiment with 200 genes
res_200 = evaluate_pipeline(200)

# 4. 4-class F1 metric
print("\n--- 4-CLASS F1 ANALYSIS (Merging 5.0 and 8.0 Gy) ---")
# Use the predictions from the 100 gene run
y_true_raw = res_100["all_true_labels"]
y_pred_raw = res_100["all_predictions"]

def map_to_4class(val):
    if val >= 5.0:
        return "High"
    return str(val)

y_true_4class = [map_to_4class(y) for y in y_true_raw]
y_pred_4class = [map_to_4class(y) for y in y_pred_raw]

macro_f1_4c = f1_score(y_true_4class, y_pred_4class, average="macro")
print(f"Original 5-class Macro F1: {res_100['overall_macro_f1']:.4f}")
print(f"Mapped 4-class Macro F1:   {macro_f1_4c:.4f}")
print("\nPer-class breakdown (4-class):")
from sklearn.metrics import classification_report
print(classification_report(y_true_4class, y_pred_4class))
