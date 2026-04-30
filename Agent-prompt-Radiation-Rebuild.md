# Agent Prompt: Clean Rebuild — Dual-Tool Radiation Biodosimetry & Simulation System

## HOW TO USE THIS PROMPT (Antigravity Orchestration Instructions)

You are being given a phased build specification. Follow these orchestration rules strictly:

- **Execute one phase at a time.** Do not begin Phase N+1 until Phase N has passed its validation gate.
- **Each phase ends with a checkpoint.** Run the checkpoint tests before proceeding. If any test fails, fix it within the current phase — do not carry failures forward.
- **Write tests before implementation** for every data transformation. The test defines the contract; the code fulfills it.
- **All logging must be set up in Phase 0** and used consistently from Phase 1 onward. Never use bare `print()` statements anywhere in the codebase.
- **Module interfaces are sacred.** Each module exposes a clean function signature. Downstream phases import from upstream modules — they never re-implement logic.
- **If you are uncertain about a scientific decision**, log a `WARN` and insert a `# SCIENCE_REVIEW:` comment. Do not guess silently.
- **Do not skip documentation.** Every function gets a NumPy-style docstring on the first pass, not as a cleanup step.

---

## Project Overview

You are building a production-grade computational suite for space radiation biology with two independent, decoupled analysis pipelines exposed through a unified Streamlit dashboard.

**Tool 1:** A machine learning pipeline that ingests gene expression microarray data from irradiated human blood samples and predicts absorbed radiation dose class (0, 0.5, 2, 5, 8 Gy) using Leave-One-Donor-Out cross-validation with zero data leakage.

**Tool 2:** A physics-informed forward simulation pipeline that computes theoretical radiation dose, Linear Energy Transfer (LET), and empirical biological risk for configurable space mission profiles.

**Scientific bridge:** Tool 2's simulated dose output can be passed into Tool 1's trained model to generate a predicted transcriptomic dose class — this is the integrating scientific narrative of the system.

**Dataset:** GEO GSE44201, platform GPL6848 (Agilent microarray). 50 samples from 10 distinct donors across 2 timepoints (6hr, 24hr) and 5 doses (0, 0.5, 2, 5, 8 Gy).

---

## Repository Structure

```
radiation_project/
├── README.md
├── requirements.txt
├── pytest.ini
├── .env.example
│
├── config/
│   └── settings.py               # All constants, paths, hyperparameter grids
│
├── logs/                          # Auto-created at runtime
│
├── data/
│   ├── raw/                       # GSE44201 series matrix, GPL6848 annotation
│   ├── interim/                   # Outputs of Phase 1 (parsed, pre-transform)
│   └── processed/                 # Final analysis-ready artifacts
│
├── tool1_ml/
│   ├── __init__.py
│   ├── phase1_ingest.py           # Data parsing, donor identity resolution
│   ├── phase2_cv_pipeline.py      # Master CV loop (orchestrates phases 2–4 inside)
│   ├── phase2_preprocess.py       # Imputation + normalization (fold-aware)
│   ├── phase3_de.py               # Differential expression (fold-aware)
│   ├── phase4_model.py            # Feature selection + ML + nested GridSearch
│   ├── phase5_validation.py       # Permutation test
│   └── phase6_interpret.py        # SHAP + pathway enrichment
│
├── tool2_sim/
│   ├── __init__.py
│   ├── environment.py             # Base flux environments
│   ├── spenvis_parser.py          # SPENVIS GCR differential flux parser
│   ├── shielding.py               # Attenuation model
│   ├── dose.py                    # Dose rate proxy
│   ├── let.py                     # Energy-weighted LET
│   └── risk_model.py              # Empirical risk (explicitly flagged as heuristic)
│
├── integration/
│   └── bridge.py                  # Tool 2 dose → Tool 1 model prediction
│
├── tests/
│   ├── test_phase1.py
│   ├── test_phase2.py
│   ├── test_phase3.py
│   ├── test_phase4.py
│   ├── test_phase5.py
│   ├── test_tool2.py
│   └── test_bridge.py
│
└── streamlit_app.py               # Unified dashboard (6 tabs)
```

---

## Phase 0: Project Scaffold & Logging Infrastructure

### Goal
Create the skeleton, configure structured logging, and set up configuration management. Nothing scientific happens here.

### 0.1 — Dependencies (`requirements.txt`)

```
# Core
numpy>=1.24
pandas>=2.0
scipy>=1.11
scikit-learn>=1.3
statsmodels>=0.14

# ML
xgboost>=2.0
shap>=0.44

# Bioinformatics
gseapy>=1.1
GEOparse>=2.0

# Visualization
matplotlib>=3.7
seaborn>=0.13
plotly>=5.18

# App
streamlit>=1.32

# Testing
pytest>=7.4
pytest-cov>=4.1

# Utilities
python-dotenv>=1.0
loguru>=0.7
```

### 0.2 — Logging Setup

Create `config/logging_setup.py`. Use `loguru` exclusively. Every module imports from here.

```python
from loguru import logger
import sys
from pathlib import Path

def setup_logging(log_dir: str = "logs", level: str = "DEBUG") -> None:
    """
    Configure global logging for the radiation project.

    Sets up two sinks:
      - stderr: INFO and above, human-readable
      - rotating file: DEBUG and above, machine-parseable

    Parameters
    ----------
    log_dir : str
        Directory where log files are written. Created if absent.
    level : str
        Minimum log level for file sink. Default 'DEBUG'.
    """
    Path(log_dir).mkdir(exist_ok=True)
    logger.remove()
    logger.add(sys.stderr, level="INFO",
               format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - {message}")
    logger.add(f"{log_dir}/pipeline_{{time:YYYY-MM-DD}}.log",
               level=level, rotation="50 MB", retention="10 days",
               format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}")
```

**Logging conventions to follow throughout all phases:**

| Event type | Level | Example |
|---|---|---|
| Phase start/end | `INFO` | `logger.info("Phase 3 DE — fold 4/10 started")` |
| Key shape/count | `DEBUG` | `logger.debug(f"Training genes after filter: {n_genes}")` |
| Approximation or heuristic | `WARNING` | `logger.warning("Beer-Lambert applied to HZE — known approximation")` |
| Data quality issue | `WARNING` | `logger.warning(f"Probe {pid} has {pct:.1f}% missing — dropping")` |
| Unresolvable ambiguity | `ERROR` + comment | `# SCIENCE_REVIEW: assumption made here` |
| Phase checkpoint passed | `INFO` | `logger.info("CHECKPOINT Phase 3 passed — 10/10 folds complete")` |

### 0.3 — Configuration (`config/settings.py`)

```python
from pathlib import Path

# === Paths ===
ROOT = Path(__file__).parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
LOG_DIR = ROOT / "logs"

# === Dataset ===
GEO_ACCESSION = "GSE44201"
PLATFORM = "GPL6848"
DOSES = [0.0, 0.5, 2.0, 5.0, 8.0]          # Gy
TIMEPOINTS = [6, 24]                          # hours
N_DONORS = 10
N_SAMPLES = 50
MISSING_PROBE_THRESHOLD = 0.30               # Drop probes with >30% missing

# === Preprocessing ===
KNN_K = 5

# === Differential Expression ===
FDR_THRESHOLD = 0.05
TOP_N_DE_GENES = 100                         # Features passed to ML per fold

# === Cross-validation ===
N_FOLDS = 10                                 # = N_DONORS (LODO)
RANDOM_STATE = 42

# === Model ===
PERMUTATION_N_ITER = 1000

RF_PARAM_GRID = {
    "n_estimators": [100, 300],
    "max_depth": [None, 5, 10],
    "min_samples_leaf": [1, 2],
}
XGB_PARAM_GRID = {
    "n_estimators": [100, 200],
    "max_depth": [3, 6],
    "learning_rate": [0.05, 0.1],
}

# === Tool 2 Physics ===
# Mass attenuation coefficients (cm²/g) — custom heuristics for GeV GCR range.
# SCIENCE_REVIEW: These are approximate. Not from NIST tables.
# Beer-Lambert is a known oversimplification for HZE particles (no fragmentation).
# All Tool 2 outputs must be labeled "heuristic estimates" in the UI.
MU_COEFFICIENTS = {
    "aluminum":     {"proton": 0.070, "helium": 0.090, "hze": 0.120},
    "polyethylene": {"proton": 0.055, "helium": 0.072, "hze": 0.095},
    "water":        {"proton": 0.060, "helium": 0.078, "hze": 0.100},
}
K_DOSE = {"proton": 1.2e-6, "helium": 4.8e-6, "hze": 2.0e-5}  # Gy per (flux × MeV/n)
K_RISK = 0.002          # Empirical scalar — unitless heuristic
LET_VALUES = {"proton": 0.5, "helium": 2.2, "hze": 150.0}      # keV/μm nominal
```

### 0.4 — Checkpoint 0

```
[ ] requirements.txt installs cleanly in a fresh venv
[ ] setup_logging() creates log file and writes to stderr
[ ] settings.py imports without error
[ ] All data/ subdirectories exist
```

---

## Phase 1: Data Ingestion & Donor Identity Resolution

**File:** `tool1_ml/phase1_ingest.py`

### 1.1 — Download & Parse

Use `GEOparse` to download GSE44201. Extract:
- Expression matrix (probes × samples)
- Sample metadata: `geo_accession`, `title`, `characteristics_ch1` (parses dose, timepoint, gender, age, rep number)

```python
def download_and_parse(geo_id: str, dest_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Download GEO series and extract expression matrix and metadata.

    Returns
    -------
    expr : pd.DataFrame
        Shape (n_probes, n_samples). Index = probe IDs, columns = GSM accessions.
    meta : pd.DataFrame
        One row per sample. Columns: gsm, dose_gy, timepoint_hr, rep, gender, age.
    """
```

### 1.2 — Donor Identity Resolution (Critical)

This is the pivot from the previous version. **Do not assume rep numbers are shared across timepoints.**

```python
def resolve_donor_ids(meta: pd.DataFrame) -> pd.DataFrame:
    """
    Assign unambiguous donor_id to each sample.

    Strategy
    --------
    For each rep number, compare (gender, age) at 6hr vs 24hr.
    If they match → same donor, assign donor_id = f"Donor_{rep:02d}".
    If they differ → distinct donors, assign donor_id = f"{timepoint}hr_Donor_{rep:02d}".

    This must be verified per-rep, not assumed globally.

    Logs a WARNING for every rep where identity is ambiguous (gender/age mismatch).
    """
```

Log a table at INFO level showing the full donor resolution outcome:

```
INFO | Donor resolution complete:
     rep  6hr_gender  6hr_age  24hr_gender  24hr_age  resolved_id
     1    Female      28       Female       28         Donor_01  [SAME]
     2    Female      20       Male         47         6hr_Donor_02 / 24hr_Donor_02  [SPLIT]
     ...
```

### 1.3 — Probe Annotation

Download GPL6848 annotation. Map probe IDs to gene symbols. Where multiple probes map to the same gene, **keep all probes at this stage** — aggregation happens inside the CV fold (Phase 2), not here.

```python
def load_probe_annotation(platform: str, dest_dir: Path) -> pd.DataFrame:
    """
    Returns DataFrame with columns: probe_id, gene_symbol.
    Probes with no gene annotation are retained with gene_symbol = NaN.
    """
```

### 1.4 — Save Interim Artifacts

```python
# data/interim/expression_raw.parquet    — probes × samples, float32
# data/interim/metadata.parquet          — sample metadata with donor_id
# data/interim/probe_annotation.parquet  — probe_id → gene_symbol
```

### 1.5 — Checkpoint 1

```python
# tests/test_phase1.py
def test_sample_count():
    assert meta.shape[0] == 50

def test_donor_count():
    assert meta["donor_id"].nunique() == 10

def test_no_rep_assumed_across_timepoints():
    # For every rep that showed gender/age mismatch, donor_id must be timepoint-prefixed
    ...

def test_all_doses_present():
    assert set(meta["dose_gy"].unique()) == {0.0, 0.5, 2.0, 5.0, 8.0}

def test_expression_shape():
    expr = pd.read_parquet(DATA_INTERIM / "expression_raw.parquet")
    assert expr.shape[1] == 50
```

---

## Phase 2: The CV Loop Architecture (Master Orchestrator)

**File:** `tool1_ml/phase2_cv_pipeline.py`

This is the most architecturally important file. It defines the outer LODO loop and calls Phases 3–4 **entirely inside each fold**. Nothing from Phase 3 or 4 touches data from the held-out fold.

### 2.1 — Loop Structure

```python
def run_lodo_pipeline(
    expr: pd.DataFrame,
    meta: pd.DataFrame,
    probe_annotation: pd.DataFrame,
) -> dict:
    """
    Execute the full Leave-One-Donor-Out cross-validation pipeline.

    For each fold k (donor k held out):
      1. Split: train_idx, test_idx = all samples NOT from donor k, samples FROM donor k
      2. Preprocess: fit imputer + normalizer on train ONLY, transform both
      3. Aggregate probes to genes: fit on train, apply to test
      4. DE: run OLS + BH on train ONLY to select top N genes
      5. Subset features: select top N DE gene columns on train, apply same columns to test
      6. Model: nested GridSearch on train (inner 5-fold stratified CV)
      7. Predict: apply best model to test
      8. Record: predictions, true labels, fold id, feature importances

    Returns
    -------
    results : dict with keys:
        "fold_results"     — list of per-fold dicts
        "all_predictions"  — concatenated across folds
        "all_true_labels"  — concatenated across folds
        "feature_votes"    — dict of gene → n_folds selected
    """
    donors = meta["donor_id"].unique()
    assert len(donors) == N_FOLDS, f"Expected {N_FOLDS} donors, got {len(donors)}"

    fold_results = []

    for fold_idx, held_out_donor in enumerate(donors):
        logger.info(f"FOLD {fold_idx+1}/{N_FOLDS} — holding out: {held_out_donor}")

        train_mask = meta["donor_id"] != held_out_donor
        test_mask  = meta["donor_id"] == held_out_donor

        X_train_raw = expr.loc[:, train_mask]
        X_test_raw  = expr.loc[:, test_mask]
        y_train = meta.loc[train_mask, "dose_gy"].values
        y_test  = meta.loc[test_mask, "dose_gy"].values

        # ── Phase 2: Preprocess (fold-aware) ──────────────────────────────
        X_train_pp, X_test_pp = preprocess_fold(
            X_train_raw, X_test_raw,
            probe_annotation=probe_annotation,
            missing_threshold=MISSING_PROBE_THRESHOLD,
            knn_k=KNN_K,
        )
        # X_train_pp, X_test_pp are now genes × samples DataFrames
        # imputer and normalizer were fit on train only

        # ── Phase 3: Differential Expression (fold-aware) ─────────────────
        de_results = run_de_fold(X_train_pp, y_train, meta.loc[train_mask])
        top_genes = de_results.head(TOP_N_DE_GENES)["gene"].tolist()
        logger.debug(f"  Fold {fold_idx+1}: {len(top_genes)} DE genes selected from train")

        X_train_feat = X_train_pp.loc[top_genes].T  # samples × genes
        X_test_feat  = X_test_pp.loc[top_genes].T

        # ── Phase 4: Model + nested GridSearch ────────────────────────────
        fold_result = run_model_fold(
            X_train_feat, y_train,
            X_test_feat,  y_test,
            fold_idx=fold_idx,
            top_genes=top_genes,
        )
        fold_results.append(fold_result)
        logger.info(f"  Fold {fold_idx+1} F1: {fold_result['macro_f1']:.4f}")

    return aggregate_fold_results(fold_results)
```

**The golden rule: `preprocess_fold`, `run_de_fold`, and `run_model_fold` receive only the data they are allowed to see at call time. They must not access any global expression matrix or metadata.**

---

## Phase 2 (Implementation): Preprocessing — Fold-Aware

**File:** `tool1_ml/phase2_preprocess.py`

```python
def preprocess_fold(
    X_train_raw: pd.DataFrame,
    X_test_raw: pd.DataFrame,
    probe_annotation: pd.DataFrame,
    missing_threshold: float,
    knn_k: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Full preprocessing pipeline for one CV fold. All fitting on train only.

    Steps
    -----
    1. Drop probes with > missing_threshold fraction missing in train set.
       Apply the same probe mask to test (test may have different missing pattern — that's fine).
    2. KNN imputation: fit KNNImputer(n_neighbors=knn_k) on train, transform both.
    3. Quantile normalization: fit QuantileTransformer on train, transform both.
       (Per-feature, output_distribution='normal', to approximate limma normalizeBetweenArrays)
    4. Probe-to-gene aggregation: for each gene, take median of probes in train,
       fit that mapping, apply identical probe selection to test.
       Genes with all probes dropped in step 1 are excluded entirely.

    Returns
    -------
    X_train_genes : pd.DataFrame — shape (n_genes, n_train_samples)
    X_test_genes  : pd.DataFrame — shape (n_genes, n_test_samples)

    Notes
    -----
    QuantileTransformer here is a per-feature (per-probe) normalization,
    not a cross-sample normalization. For true between-array normalization
    on the training set, consider RobustScaler(quantile_range=(25,75)) as
    an alternative that is simpler to justify.

    # SCIENCE_REVIEW: True quantile normalization (limma-style) operates
    # across samples simultaneously — that operation by definition sees all
    # training samples together and cannot leak test information as long as
    # test samples are transformed using the rank mapping learned from train.
    # The implementation must enforce this.
    """
```

### Checkpoint 2

```python
def test_no_test_data_in_imputer():
    """Fit imputer on train subset. Verify test samples were not used."""
    # Corrupt one test sample with all-zeros. After transform, train stats unchanged.
    ...

def test_gene_count_consistent_across_folds():
    """Gene set may vary per fold (different probes dropped). Verify this is handled."""
    ...

def test_no_nan_after_imputation():
    X_train, X_test = preprocess_fold(...)
    assert not X_train.isna().any().any()
    assert not X_test.isna().any().any()
```

---

## Phase 3 (Implementation): Differential Expression — Fold-Aware

**File:** `tool1_ml/phase3_de.py`

```python
def run_de_fold(
    X_train_genes: pd.DataFrame,
    y_train: np.ndarray,
    meta_train: pd.DataFrame,
) -> pd.DataFrame:
    """
    Identify differentially expressed genes using training data only.

    Model
    -----
    OLS linear model per gene: expression ~ C(dose_gy) + C(timepoint_hr) + donor_id_numeric
    donor_id is encoded as a fixed numeric covariate (integer code, not one-hot) to
    absorb donor variation without spending N_donor-1 degrees of freedom as dummies.

    # SCIENCE_REVIEW: The preferred model is a linear mixed model with donor_id
    # as a random intercept (statsmodels.MixedLM). Fixed-effect encoding here is
    # a known approximation. If runtime permits, replace with MixedLM.

    Contrast
    --------
    Each non-zero dose vs. 0 Gy control. Combine p-values across contrasts
    using the minimum p-value (most significant contrast) per gene.

    Correction
    ----------
    Benjamini-Hochberg FDR correction across all genes.

    Returns
    -------
    de_results : pd.DataFrame
        Columns: gene, min_pval, fdr_qval, mean_log2fc, n_contrasts_sig
        Sorted ascending by fdr_qval.
        All genes returned (not filtered by FDR here — caller decides threshold).
    """
```

**Implementation note:** The model must be fit and contrasts computed entirely from `X_train_genes` and `meta_train`. No global data access.

### Checkpoint 3

```python
def test_de_uses_only_train_samples():
    """DE results must not change when test sample values are modified."""
    results_before = run_de_fold(X_train, y_train, meta_train)
    # Modify X_test (should not affect DE)
    results_after = run_de_fold(X_train, y_train, meta_train)
    pd.testing.assert_frame_equal(results_before, results_after)

def test_de_returns_all_genes():
    results = run_de_fold(X_train, y_train, meta_train)
    assert len(results) == X_train.shape[0]  # all genes represented

def test_top_genes_are_biologically_plausible():
    # After full pipeline, verify TP53 or CDKN1A appear in top 100 genes
    # in at least 5/10 folds (known radiation response genes)
    ...
```

---

## Phase 4 (Implementation): Modeling — Nested GridSearch

**File:** `tool1_ml/phase4_model.py`

```python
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
    (ElasticNet and SVM omitted: ElasticNet is a regressor by default and needs
    careful multiclass handling; SVM is slow on this feature space. Add back if needed.)

    Selection criterion: macro-averaged F1.

    Returns
    -------
    dict with keys:
        fold_idx, donor_held_out, best_model_name, best_params,
        y_pred, y_true, macro_f1, per_class_f1,
        feature_importances (dict: gene → importance),
        n_test_samples
    """
```

### Aggregate Results

```python
def aggregate_fold_results(fold_results: list[dict]) -> dict:
    """
    Aggregate LODO fold results into final metrics.

    Computes
    --------
    - Overall macro F1 (concatenated predictions across all folds)
    - Per-fold F1 with mean ± std (this is the honest reported metric)
    - Confusion matrix (all folds pooled)
    - Feature vote counts: how many folds selected each gene
    - Best model frequency: which model won most folds

    Reporting convention
    --------------------
    ALWAYS report: mean_f1 ± std_f1 across folds.
    The single pooled macro-F1 is secondary.
    This prevents over-claiming on a small dataset.
    """
```

### Checkpoint 4

```python
def test_gridsearch_inner_cv_uses_only_train():
    """GridSearchCV must not receive any test indices."""
    ...

def test_predictions_cover_all_samples():
    """Every sample appears as test exactly once across all folds."""
    all_test_indices = [r["test_indices"] for r in fold_results]
    assert len(set().union(*all_test_indices)) == N_SAMPLES

def test_metric_reporting_includes_std():
    summary = aggregate_fold_results(fold_results)
    assert "f1_mean" in summary
    assert "f1_std" in summary
```

---

## Phase 5: Permutation Validation

**File:** `tool1_ml/phase5_validation.py`

```python
def run_permutation_test(
    expr: pd.DataFrame,
    meta: pd.DataFrame,
    probe_annotation: pd.DataFrame,
    n_iter: int = PERMUTATION_N_ITER,
) -> dict:
    """
    Validate predictive signal via label permutation.

    For each iteration:
      - Shuffle dose_gy labels across all samples (preserving donor-timepoint structure)
      - Run the FULL LODO pipeline (including DE and preprocessing inside each fold)
      - Record pooled macro F1

    Compute empirical p-value:
      p = (n_permutations where permuted_f1 >= observed_f1 + 1) / (n_iter + 1)

    IMPORTANT: p is reported as p < {1/(n_iter+1):.4f} if zero permutations exceed
    observed F1. It is NEVER reported as p = 0.000.

    # SCIENCE_REVIEW: Full pipeline permutation (including DE inside fold) is correct.
    # A permutation that only shuffles model inputs after DE would give an overly
    # optimistic null distribution because DE was fit on permuted labels too.
    """
```

**Note:** Full pipeline permutation is expensive. If runtime is prohibitive, use a fast approximation: run permutation on the feature-selected data using the stored top-gene subsets from the real run. Log a warning if this shortcut is used.

---

## Phase 6: Interpretation

**File:** `tool1_ml/phase6_interpret.py`

### SHAP

```python
def compute_shap_values(fold_results: list[dict]) -> dict:
    """
    Compute SHAP feature importances aggregated across folds.

    Uses TreeExplainer for Random Forest / XGBoost models.
    Aggregates mean absolute SHAP value per gene across all folds where that gene was selected.
    Genes not selected in a fold contribute 0 to that fold's aggregate.

    Returns directional SHAP: mean signed SHAP per dose class per gene.
    """
```

### Pathway Enrichment

```python
def run_enrichment(top_genes_by_votes: list[str]) -> dict:
    """
    Run pathway enrichment on genes selected in >= 5/10 folds (consensus gene set).

    Databases: KEGG_2021_Human, GO_Biological_Process_2023, WikiPathways_2023_Human

    Returns top 20 pathways per database, ranked by adjusted p-value.

    Framing note: finding p53 signaling and DNA damage response is EXPECTED for
    radiation data. Report these as confirmatory validity checks. Highlight any
    non-canonical pathways (e.g., immune checkpoint, NF-κB, circadian rhythm)
    as the scientifically novel findings.
    """
```

---

## Tool 2: Space Mission Radiation Simulator

### General Architecture Rule

Every Tool 2 output — in code, logs, and UI — must carry an explicit caveat label. Create a module-level constant:

```python
TOOL2_DISCLAIMER = (
    "All Tool 2 outputs are heuristic estimates based on simplified physical models. "
    "Beer-Lambert shielding does not account for nuclear fragmentation. "
    "The risk formula is an empirical proxy, not a validated radiobiological model. "
    "Do not use for operational mission planning."
)
```

Log `TOOL2_DISCLAIMER` at `WARNING` level at the start of every Tool 2 computation.

---

### `tool2_sim/environment.py`

```python
ENVIRONMENTS = {
    "LEO": {
        "proton":  {"flux": 1.0e7,  "energy_mev": 100.0},   # particles/cm²/day
        "helium":  {"flux": 1.5e5,  "energy_mev": 400.0},
        "hze":     {"flux": 5.0e3,  "energy_mev": 1000.0},
    },
    "Deep Space": {
        "proton":  {"flux": 4.0e7,  "energy_mev": 500.0},
        "helium":  {"flux": 6.0e5,  "energy_mev": 900.0},
        "hze":     {"flux": 2.0e4,  "energy_mev": 2000.0},
    },
    "Lunar Surface": {
        "proton":  {"flux": 2.5e7,  "energy_mev": 300.0},
        "helium":  {"flux": 3.0e5,  "energy_mev": 700.0},
        "hze":     {"flux": 1.0e4,  "energy_mev": 1500.0},
    },
    "Mars Transit": {
        "proton":  {"flux": 5.0e7,  "energy_mev": 600.0},
        "helium":  {"flux": 8.0e5,  "energy_mev": 1000.0},
        "hze":     {"flux": 3.0e4,  "energy_mev": 2500.0},
    },
}

# SCIENCE_REVIEW: These values are normalized relative baselines, not measured fluxes.
# They encode relative environment severity, not absolute particle counts.
# Calibrated so 180-day Mars transit at 10 g/cm² Al yields ~0.5–0.6 Gy.
```

---

### `tool2_sim/spenvis_parser.py`

```python
def parse_spenvis_gcr(filepath: Path) -> dict:
    """
    Parse a SPENVIS GCR differential flux export (ISO 15390 model).

    Input format: tab-separated, columns = [Energy_MeV_n, dFlux_proton, dFlux_He, ...]

    Integration method
    ------------------
    For each particle species, compute:
        total_flux = Σ (dFlux_i × ΔE_i)    using trapezoidal rule
        mean_energy = Σ (dFlux_i × E_i × ΔE_i) / total_flux

    HZE particles (Li through Fe, Z=3..26):
        hze_flux     = Σ_species Σ_bins (dFlux × ΔE)          # true particle count
        hze_bio_weight = Σ_species Σ_bins (Z² × dFlux × ΔE)   # biological weighting index

    CRITICAL: hze_bio_weight is NEVER treated as a particle flux.
    It is a dimensionless index used ONLY in risk_model.py.
    These two quantities live in separate dict keys and must never be summed.

    Returns
    -------
    dict: {
        "proton":  {"flux": float, "energy_mev": float},
        "helium":  {"flux": float, "energy_mev": float},
        "hze": {
            "flux":       float,   # particles/cm²/day — for shielding physics
            "bio_weight": float,   # Z²-weighted index  — for risk model only
            "energy_mev": float,
        }
    }
    """
```

---

### `tool2_sim/shielding.py`

```python
def apply_shielding(
    particle_dict: dict,
    material: str,
    thickness_g_cm2: float,
) -> dict:
    """
    Apply Beer-Lambert exponential attenuation to particle fluxes.

    flux_out = flux_in × exp(-μ × thickness)

    IMPORTANT
    ---------
    Only hze["flux"] is attenuated (the particle count).
    hze["bio_weight"] is updated proportionally using the same attenuation factor
    as hze["flux"] — this is physically justified because bio_weight tracks
    the same particle population, just Z²-weighted.

    WARNING: Beer-Lambert is invalid for GCR protons and HZE above ~1 GeV/n.
    Nuclear fragmentation, spallation, and Bragg peak effects are not modeled.
    This function logs a WARNING on every call.

    Parameters
    ----------
    material : str — must be a key in MU_COEFFICIENTS
    thickness_g_cm2 : float — shielding areal density

    Returns
    -------
    Attenuated particle_dict (same structure, modified flux values)
    """
    logger.warning(
        f"Beer-Lambert shielding applied ({material}, {thickness_g_cm2} g/cm²). "
        "Known approximation — nuclear fragmentation not modeled."
    )
```

---

### `tool2_sim/dose.py`

```python
def compute_dose_rate(particle_dict: dict) -> float:
    """
    Compute proportional dose rate proxy (Gy/day).

    dose_rate = Σ_species (flux_species × energy_species × K_species)

    K constants are calibration scalars in config/settings.py.
    Calibrated so Mars transit (180 days, 10 g/cm² Al) yields ~0.5–0.6 Gy.

    Returns float: dose rate in Gy/day.

    # SCIENCE_REVIEW: True dose requires LET-dependent stopping power integration.
    # This proportional model is a heuristic calibrated to one reference scenario.
    """
```

---

### `tool2_sim/let.py`

```python
def compute_energy_weighted_let(particle_dict: dict) -> float:
    """
    Compute energy-weighted mean Linear Energy Transfer (keV/μm).

    LET_mean = Σ_species (flux × energy × LET_nominal) / Σ_species (flux × energy)

    Justification
    -------------
    Flux-only weighting allows abundant low-LET protons to dominate, hiding
    the disproportionate biological impact of sparse HZE particles.
    Energy weighting reflects the radiation field's total stopping power more faithfully.

    LET_nominal values are single-point approximations from config/settings.py.
    # SCIENCE_REVIEW: True LET is energy-dependent. Tabulated LET(E) curves
    # (e.g., from NIST PSTAR/ASTAR) would improve accuracy significantly.

    Returns float: mean LET in keV/μm.
    """
```

---

### `tool2_sim/risk_model.py`

```python
# SCIENCE_REVIEW: The following risk formula is a custom heuristic.
# It is NOT a validated radiobiological model.
# It does NOT implement ICRP Publication 103 or NASA's NSCR model.
# The sqrt(dose_rate) term has no published precedent.
# This formula is appropriate ONLY for relative comparison between mission profiles.
# It must never be cited as a predictive health risk estimate.

RISK_FORMULA_DISCLAIMER = (
    "Risk index is a custom heuristic: K × Dose × (1 + LET/100) × sqrt(DoseRate). "
    "Not equivalent to ICRP effective dose or NASA NSCR excess cancer risk. "
    "Use for relative mission comparison only."
)

def compute_empirical_risk(
    dose_gy: float,
    let_kev_um: float,
    dose_rate_gy_day: float,
    hze_bio_weight: float,
) -> dict:
    """
    Compute heuristic biological risk index.

    Formula
    -------
    risk_index = K_RISK × dose_gy × (1 + let_kev_um / 100) × sqrt(dose_rate_gy_day)

    hze_bio_weight is logged but not used in the primary formula — it is available
    for future extension (e.g., adding a Z²-scaled term).

    Returns
    -------
    dict: {
        "risk_index": float,
        "dose_gy": float,
        "let_kev_um": float,
        "dose_rate_gy_day": float,
        "disclaimer": RISK_FORMULA_DISCLAIMER,
    }
    """
    logger.warning(RISK_FORMULA_DISCLAIMER)
```

---

## Integration Bridge

**File:** `integration/bridge.py`

```python
def simulate_to_prediction(
    mission_profile: str,
    duration_days: float,
    material: str,
    thickness_g_cm2: float,
    trained_models: list,          # best models from each LODO fold
    top_gene_sets: list[list],     # top genes from each fold
    label_encoder,
) -> dict:
    """
    Bridge Tool 2 simulation output to Tool 1 ML prediction.

    Workflow
    --------
    1. Run Tool 2 pipeline → get dose_gy (simulated)
    2. Map simulated dose to nearest Tool 1 dose class:
       {0.0, 0.5, 2.0, 5.0, 8.0}
    3. Return: simulated dose, nearest dose class, and model confidence
       (ensemble vote across LODO fold models for that dose class)

    IMPORTANT: This is a dose-class lookup, NOT a gene expression prediction.
    Tool 1 predicts dose from expression — the reverse (expression from dose)
    requires a generative model that does not exist here.
    The bridge asks: "If this simulated dose were observed in a patient,
    what class would our model assign?" — useful for calibration comparison.

    Logs the mapping at INFO level with explicit uncertainty framing.
    """
```

---

## Streamlit Dashboard

**File:** `streamlit_app.py`

### Structure: 6 Tabs

```python
tabs = st.tabs([
    "Overview & Data",
    "Differential Expression",
    "ML Models",
    "Interpretation",
    "Space Simulator",
    "Mission Bridge",        # New tab connecting Tool 2 → Tool 1
])
```

### Tab 1: Overview & Data
- Dataset summary table (50 samples, 10 donors, 2 timepoints, 5 doses)
- Donor identity resolution table (show the rep mismatch clearly)
- PCA colored by dose and by donor
- Raw CSV download buttons

### Tab 2: Differential Expression
- Fold selector (which fold's DE to view)
- Volcano plot (interactive Plotly: x=log2FC, y=-log10(FDR q-val), color by significance)
- Top 50 gene heatmap (samples × genes, annotated by dose and timepoint)
- Download DE results CSV

### Tab 3: ML Models
- **Primary metric displayed:** `Mean Macro-F1: {mean:.3f} ± {std:.3f} (n=10 folds)`
  - The ± std MUST be shown. Do not display a single number without uncertainty.
- Per-fold F1 bar chart
- Confusion matrix (pooled across folds)
- Best model frequency table
- Permutation test: histogram of null distribution + observed F1 marked + "p < 0.001" label

### Tab 4: Interpretation
- SHAP beeswarm plot (top 20 genes, all folds aggregated)
- SHAP bar chart (mean absolute value)
- Gene vote heatmap (which genes selected across which folds)
- Pathway enrichment: top 10 pathways per database, bar chart with adjusted p-values
- Note in UI: "p53 and DNA damage pathways are confirmatory. Highlighted below are non-canonical findings."

### Tab 5: Space Simulator
- Mission selector (LEO / Deep Space / Lunar Surface / Mars Transit / Upload SPENVIS file)
- Duration slider (days)
- Material selector + thickness slider
- Output: Dose (Gy), LET (keV/μm), Risk Index
- **Disclaimer banner (always visible, cannot be dismissed):**
  > ⚠️ All outputs are heuristic estimates. Beer-Lambert shielding does not model nuclear fragmentation. Risk index is not an ICRP or NASA NSCR model. Do not use for mission planning.
- Comparison table: show all 4 environments side by side for the selected parameters

### Tab 6: Mission Bridge
- User selects a mission profile and duration (same inputs as Tab 5)
- Displays: Simulated dose (Gy) → Nearest Tool 1 dose class → Model ensemble vote
- Framing text: "If a crew member received this simulated dose, our transcriptomic classifier would assign dose class X with Y% vote confidence across LODO fold models."
- Show the dose-class mapping as a visual scale

---

## Documentation Requirements

### Every function must have:
1. A NumPy-style docstring with Parameters, Returns, and Notes sections
2. Any scientific approximation noted in a `# SCIENCE_REVIEW:` comment
3. Any known limitation noted inline

### `README.md` must contain:
1. Project overview (2 paragraphs)
2. Setup instructions (venv, pip install, data download)
3. How to run: `python -m tool1_ml.phase2_cv_pipeline` and `streamlit run streamlit_app.py`
4. A **Known Limitations** section covering:
   - Beer-Lambert shielding oversimplification
   - OLS vs. mixed model for donor effects
   - Empirical risk formula is uncited heuristic
   - Tool 2 flux baselines are relative, not measured
5. A **Reproducibility** section: random seed, Python version, key package versions

### `tests/` must include a `conftest.py` with shared fixtures:
- Small synthetic expression matrix (10 probes, 20 samples, 2 donors, 5 doses)
- Matching metadata
- These fixtures are used for unit tests so tests do not require the real GEO download

---

## Final Validation Checklist (Run Before Submission)

```bash
pytest tests/ --cov=tool1_ml --cov=tool2_sim --cov=integration --cov-report=term-missing
```

Expected outcomes:
```
[ ] test_phase1: 5/5 pass
[ ] test_phase2: 3/3 pass
[ ] test_phase3: 3/3 pass
[ ] test_phase4: 3/3 pass
[ ] test_phase5: 2/2 pass
[ ] test_tool2: all pass
[ ] test_bridge: all pass
[ ] Coverage > 75% across all modules

[ ] No bare print() calls anywhere (grep -r "^    print(" .)
[ ] No global expression matrix accessed inside fold loop
[ ] p-value reported as "p < 0.001" not "p = 0.000"
[ ] F1 reported with ± std
[ ] TOOL2_DISCLAIMER appears in every Tool 2 log output
[ ] Streamlit disclaimer banner visible on Tab 5
[ ] README Known Limitations section complete
```

---

## Antigravity Orchestration Tips

1. **Gate each phase explicitly.** Instruct your agent to run `pytest tests/test_phaseN.py` after completing Phase N and halt if any test fails. Do not let the agent proceed to Phase N+1 with a failing test.

2. **Feed phases sequentially, not all at once.** Give the agent Phase 0 → verify → Phase 1 → verify → etc. Giving the full spec at once may cause the agent to skip ahead and build Phase 4 before Phase 2 is correct.

3. **Use the `# SCIENCE_REVIEW:` comment as a signal.** After the full build, do a `grep -r "SCIENCE_REVIEW" .` pass and review every hit. These are the places where the agent made a scientific judgment call. Review each one.

4. **The CV loop is the riskiest file.** Ask the agent to generate `phase2_cv_pipeline.py` and then ask it separately: "Verify that X_test never enters the imputer fit, DE fit, or GridSearch fit. Show me the lines that prove this." This forces explicit confirmation.

5. **Logging is your debugging surface.** With loguru set up from Phase 0, you can replay any run by reading the log file. Ask the agent to ensure every fold logs: n_train_samples, n_test_samples, n_genes_after_DE, best_model, best_params, fold_F1. This is all you need to diagnose a bad fold.

6. **Test fixtures before real data.** Ask the agent to build and validate the synthetic conftest fixtures before running against real GEO data. A pipeline that passes on synthetic data has a clean architecture. A pipeline that only works on real data is fragile.

7. **Tool 2 can be built in parallel** with Phases 3–5 of Tool 1 — they share no data. If your agent supports parallel task tracks, assign Tool 2 modules (environment, shielding, dose, LET, risk) as a separate track that runs while Tool 1's CV loop is being built and tested.
```
