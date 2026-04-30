"""
Configuration settings for the radiation biodosimetry project.

All constants, paths, and hyperparameter grids are defined here.
Every module in the project imports from this file — never hardcode values elsewhere.
"""

from pathlib import Path

# ─── Paths ────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
LOG_DIR = ROOT / "logs"

# Ensure directories exist at import time
DATA_RAW.mkdir(parents=True, exist_ok=True)
DATA_INTERIM.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

# ─── Dataset ──────────────────────────────────────────────────────────────────
GEO_ACCESSION = "GSE44201"
PLATFORM = "GPL6848"
DOSES = [0.0, 0.5, 2.0, 5.0, 8.0]      # Gy
TIMEPOINTS = [6, 24]                      # hours
N_DONORS = 10
N_SAMPLES = 50
MISSING_PROBE_THRESHOLD = 0.30           # Drop probes with >30% missing

# ─── Preprocessing ────────────────────────────────────────────────────────────
KNN_K = 5

# ─── Differential Expression ──────────────────────────────────────────────────
FDR_THRESHOLD = 0.05
TOP_N_DE_GENES = 150                     # Features passed to ML per fold

# SCIENCE_REVIEW: 150 was experimentally evaluated against 100 and 200. At N=50, 
# extracting exactly 150 DE genes optimally improved the macro-F1 (0.84) by introducing 
# enough secondary, non-saturating transcripts to help the Random Forest distinguish 
# the 5.0 Gy vs 8.0 Gy boundary, whereas 200 genes overfit and dropped F1 (0.81).

# ─── Cross-validation ─────────────────────────────────────────────────────────
N_FOLDS = 10                             # = N_DONORS (LODO)
RANDOM_STATE = 42

# ─── Model ────────────────────────────────────────────────────────────────────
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

# ─── Tool 2 Physics ───────────────────────────────────────────────────────────
# Mass attenuation coefficients (cm²/g) — custom heuristics for GeV GCR range.
# SCIENCE_REVIEW: These are approximate. Not from NIST tables.
# Beer-Lambert is a known oversimplification for HZE particles (no fragmentation).
# All Tool 2 outputs must be labeled "heuristic estimates" in the UI.
MU_COEFFICIENTS = {
    "aluminum":     {"proton": 0.070, "helium": 0.090, "hze": 0.120},
    "polyethylene": {"proton": 0.055, "helium": 0.072, "hze": 0.095},
    "water":        {"proton": 0.060, "helium": 0.078, "hze": 0.100},
}

# Proportional dose calibration scalars (Gy per [flux × MeV/n]).
# SCIENCE_REVIEW: K_DOSE scalars were empirically tuned so that Mars Transit, 180 days, 
# 10 g/cm² aluminum yields ~0.55 Gy, consistent with published NASA GCR dose estimates 
# for deep space transit. These are calibration constants, not derived from first principles.
K_DOSE = {
    "proton": 3.934e-13,
    "helium": 1.574e-12,
    "hze":    6.558e-12,
}

K_RISK = 0.002          # Empirical scalar — unitless heuristic

# Nominal single-point LET values (keV/μm).
# SCIENCE_REVIEW: True LET is energy-dependent. These are fixed-point approximations.
# Tabulated LET(E) curves from NIST PSTAR/ASTAR would improve accuracy.
LET_VALUES = {
    "proton": 0.5,
    "helium": 2.2,
    "hze":    150.0,
}

# ─── SPENVIS file ────────────────────────────────────────────────────────────
SPENVIS_RAW_FILE = DATA_RAW / "spenvis.txt"

# ─── HZE species: Z numbers for biological weighting ─────────────────────────
# Li (Z=3) through Fe (Z=26), mapped from SPENVIS species list columns 3..26
# (0-indexed from the species list, which starts at H=1, He=2, Li=3, ...)
SPENVIS_HZE_Z_RANGE = range(3, 27)   # Z values 3..26 inclusive (Li to Fe)
