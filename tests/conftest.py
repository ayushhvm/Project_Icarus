"""
tests/conftest.py — Shared pytest fixtures for the radiation biodosimetry project.

All unit tests (Phases 1–6, Tool 2, bridge) can use these fixtures so that
no real GEO download is required during CI or fast local runs.

Fixture summary
---------------
synthetic_expr : pd.DataFrame
    Shape (10 probes, 20 samples), float32, log-normal values.
    Index = probe IDs ("PROBE_00" … "PROBE_09").
    Columns = GSM accessions ("GSM_00" … "GSM_19").

synthetic_meta : pd.DataFrame
    20 rows — one per sample — matching synthetic_expr columns.
    Columns: gsm, dose_gy, timepoint_hr, rep, gender, age, donor_id.
    Structure: 2 donors × 2 timepoints × 5 doses = 20 samples.

synthetic_probe_annotation : pd.DataFrame
    Maps 10 probe IDs to 8 gene symbols.
    Two probes (PROBE_00 and PROBE_01) share gene "GENE_A" to test aggregation.
"""

import numpy as np
import pandas as pd
import pytest

from config.logging_setup import setup_logging

# ─── Logging ─────────────────────────────────────────────────────────────────
# Set up logging once for all tests; idempotent.
setup_logging(log_dir="logs", level="DEBUG")

# ─── Constants for fixtures ───────────────────────────────────────────────────
N_PROBES = 10
N_SAMPLES = 20
N_DONORS = 2
DOSES = [0.0, 0.5, 2.0, 5.0, 8.0]
TIMEPOINTS = [6, 24]
RNG_SEED = 42


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def synthetic_expr() -> pd.DataFrame:
    """
    Synthetic expression matrix for unit testing.

    Returns
    -------
    pd.DataFrame
        Shape (10 probes, 20 samples), float32.
        Index: probe IDs ("PROBE_00" … "PROBE_09").
        Columns: GSM accessions ("GSM_00" … "GSM_19").
    """
    rng = np.random.default_rng(RNG_SEED)
    data = rng.lognormal(mean=6.0, sigma=1.5, size=(N_PROBES, N_SAMPLES)).astype(
        np.float32
    )
    probe_ids = [f"PROBE_{i:02d}" for i in range(N_PROBES)]
    gsm_ids = [f"GSM_{i:02d}" for i in range(N_SAMPLES)]
    return pd.DataFrame(data, index=probe_ids, columns=gsm_ids)


@pytest.fixture(scope="session")
def synthetic_meta() -> pd.DataFrame:
    """
    Sample metadata matching synthetic_expr columns.

    Returns
    -------
    pd.DataFrame
        20 rows. Columns: gsm, dose_gy, timepoint_hr, rep, gender, age, donor_id.
        Layout: 2 donors × 2 timepoints × 5 doses = 20 samples.
        donor_id values: "Donor_01", "Donor_02".
    """
    rows = []
    sample_idx = 0
    for donor_idx, (gender, age) in enumerate([("Female", 28), ("Male", 35)], start=1):
        donor_id = f"Donor_{donor_idx:02d}"
        for tp in TIMEPOINTS:
            for dose in DOSES:
                rows.append(
                    {
                        "gsm": f"GSM_{sample_idx:02d}",
                        "dose_gy": dose,
                        "timepoint_hr": tp,
                        "rep": donor_idx,
                        "gender": gender,
                        "age": age,
                        "donor_id": donor_id,
                    }
                )
                sample_idx += 1

    meta = pd.DataFrame(rows)
    assert len(meta) == N_SAMPLES, f"Expected {N_SAMPLES} rows, got {len(meta)}"
    return meta


@pytest.fixture(scope="session")
def synthetic_probe_annotation() -> pd.DataFrame:
    """
    Probe-to-gene mapping for synthetic_expr.

    Notes
    -----
    PROBE_00 and PROBE_01 both map to "GENE_A" to exercise multi-probe
    aggregation logic in Phase 2 preprocessing.
    Probes PROBE_08 and PROBE_09 have NaN gene symbols to test unannotated probe handling.

    Returns
    -------
    pd.DataFrame
        Columns: probe_id, gene_symbol.
        10 rows matching synthetic_expr index.
    """
    mapping = {
        "PROBE_00": "GENE_A",   # duplicated probe
        "PROBE_01": "GENE_A",   # duplicated probe
        "PROBE_02": "GENE_B",
        "PROBE_03": "GENE_C",
        "PROBE_04": "GENE_D",
        "PROBE_05": "GENE_E",
        "PROBE_06": "GENE_F",
        "PROBE_07": "GENE_G",
        "PROBE_08": float("nan"),  # unannotated
        "PROBE_09": float("nan"),  # unannotated
    }
    return pd.DataFrame(
        [{"probe_id": k, "gene_symbol": v} for k, v in mapping.items()]
    )
