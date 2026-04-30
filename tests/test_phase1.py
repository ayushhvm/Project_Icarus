"""
tests/test_phase1.py — Checkpoint 1 tests for Phase 1 data ingestion.

Tests run against the real interim artifacts produced by run_ingestion().
If the artifacts don't exist yet, the tests are skipped gracefully so that
the test suite can run in CI without a GEO download.

Unit-level tests for resolve_donor_ids() use synthetic data from conftest.py.
"""

import pandas as pd
import pytest

from config.settings import DATA_INTERIM, DOSES, N_DONORS, N_SAMPLES

# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _load_interim() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load metadata and expression from interim parquets, skip if absent."""
    meta_path = DATA_INTERIM / "metadata.parquet"
    expr_path = DATA_INTERIM / "expression_raw.parquet"
    if not meta_path.exists() or not expr_path.exists():
        pytest.skip("Interim artifacts not found — run phase1_ingest.run_ingestion() first")
    meta = pd.read_parquet(meta_path)
    expr = pd.read_parquet(expr_path)
    return meta, expr


# ──────────────────────────────────────────────────────────────────────────────
# Artifact-based tests (real GEO data)
# ──────────────────────────────────────────────────────────────────────────────

def test_sample_count():
    """Metadata must contain exactly 50 samples (5 doses × 2 timepoints × 5 rep donors)."""
    meta, _ = _load_interim()
    assert meta.shape[0] == N_SAMPLES, (
        f"Expected {N_SAMPLES} samples, got {meta.shape[0]}"
    )


def test_donor_count():
    """
    Exactly N_DONORS unique donor_ids must be present.

    Note: If any reps are split due to gender/age mismatch, the unique donor count
    will exceed N_DONORS. This test asserts the count equals N_DONORS (i.e., all
    reps resolve as same donor). If the real data has mismatches, this assertion
    should be relaxed to '>= N_DONORS'.
    """
    meta, _ = _load_interim()
    n = meta["donor_id"].nunique()
    assert n == N_DONORS, (
        f"Expected {N_DONORS} unique donor_ids, got {n}.\n"
        f"Unique donor_ids: {sorted(meta['donor_id'].unique())}"
    )


def test_all_doses_present():
    """All 5 dose classes (0, 0.5, 2, 5, 8 Gy) must appear in metadata."""
    meta, _ = _load_interim()
    found = set(meta["dose_gy"].dropna().unique())
    expected = set(DOSES)
    assert expected == found, f"Dose mismatch — expected {expected}, found {found}"


def test_expression_shape():
    """Expression matrix must have exactly 50 sample columns."""
    _, expr = _load_interim()
    assert expr.shape[1] == N_SAMPLES, (
        f"Expression matrix has {expr.shape[1]} columns, expected {N_SAMPLES}"
    )


def test_no_rep_assumed_across_timepoints():
    """
    For any rep where gender/age differs between 6hr and 24hr,
    donor_id must be timepoint-prefixed (e.g. '6hr_Donor_02').

    This is the anti-leakage test: if a rep maps to a split donor, the ID
    must carry a timepoint prefix so the LODO loop holds it out correctly.
    """
    meta, _ = _load_interim()

    for rep in meta["rep"].dropna().unique():
        rep = int(rep)
        rep_rows = meta[meta["rep"] == rep]

        rows_6hr = rep_rows[rep_rows["timepoint_hr"] == 6]
        rows_24hr = rep_rows[rep_rows["timepoint_hr"] == 24]

        if rows_6hr.empty or rows_24hr.empty:
            continue  # only one timepoint — skip

        g6 = rows_6hr["gender"].mode().iloc[0]
        a6 = rows_6hr["age"].mode().iloc[0]
        g24 = rows_24hr["gender"].mode().iloc[0]
        a24 = rows_24hr["age"].mode().iloc[0]

        same_donor = (g6 == g24) and (a6 == a24)
        did_6 = rows_6hr["donor_id"].iloc[0]
        did_24 = rows_24hr["donor_id"].iloc[0]

        if not same_donor:
            assert "6hr_" in str(did_6) or "24hr_" in str(did_6), (
                f"Rep {rep}: gender/age mismatch but 6hr donor_id is not prefixed: {did_6}"
            )
            assert "6hr_" in str(did_24) or "24hr_" in str(did_24), (
                f"Rep {rep}: gender/age mismatch but 24hr donor_id is not prefixed: {did_24}"
            )
        else:
            # Same donor — both timepoints must have the same non-prefixed ID
            assert did_6 == did_24, (
                f"Rep {rep}: same gender/age but 6hr_id={did_6} ≠ 24hr_id={did_24}"
            )
            assert not str(did_6).startswith("6hr_") and not str(did_6).startswith("24hr_"), (
                f"Rep {rep}: same donor but ID has unexpected prefix: {did_6}"
            )


# ──────────────────────────────────────────────────────────────────────────────
# Unit tests for resolve_donor_ids() using synthetic data
# ──────────────────────────────────────────────────────────────────────────────

def _make_meta_for_resolve(rows: list[dict]) -> pd.DataFrame:
    """Helper to create a minimal meta DataFrame for unit tests."""
    import pandas as pd
    df = pd.DataFrame(rows)
    df["dose_gy"] = df.get("dose_gy", 0.0) if "dose_gy" in df.columns else 0.0
    return df


def test_resolve_same_donor():
    """Matching gender/age across timepoints → single non-prefixed donor_id."""
    from tool1_ml.phase1_ingest import resolve_donor_ids

    rows = [
        {"rep": 1, "timepoint_hr": 6,  "dose_gy": 0.0, "gender": "female", "age": 28, "gsm": "G1"},
        {"rep": 1, "timepoint_hr": 24, "dose_gy": 0.0, "gender": "female", "age": 28, "gsm": "G2"},
    ]
    meta = pd.DataFrame(rows)
    result = resolve_donor_ids(meta)
    assert result["donor_id"].iloc[0] == "Donor_01"
    assert result["donor_id"].iloc[1] == "Donor_01"


def test_resolve_split_donor():
    """Mismatched gender/age across timepoints → timepoint-prefixed donor_ids."""
    from tool1_ml.phase1_ingest import resolve_donor_ids

    rows = [
        {"rep": 2, "timepoint_hr": 6,  "dose_gy": 0.0, "gender": "female", "age": 20, "gsm": "G3"},
        {"rep": 2, "timepoint_hr": 24, "dose_gy": 0.0, "gender": "male",   "age": 47, "gsm": "G4"},
    ]
    meta = pd.DataFrame(rows)
    result = resolve_donor_ids(meta)
    dids = result["donor_id"].tolist()
    assert "6hr_Donor_02" in dids
    assert "24hr_Donor_02" in dids


def test_resolve_multiple_reps_mixed():
    """Mix of same and split reps all resolve correctly in one call."""
    from tool1_ml.phase1_ingest import resolve_donor_ids

    rows = [
        # Rep 1 — same donor
        {"rep": 1, "timepoint_hr": 6,  "dose_gy": 0.0, "gender": "female", "age": 28, "gsm": "G1"},
        {"rep": 1, "timepoint_hr": 24, "dose_gy": 0.0, "gender": "female", "age": 28, "gsm": "G2"},
        # Rep 2 — split
        {"rep": 2, "timepoint_hr": 6,  "dose_gy": 0.0, "gender": "female", "age": 20, "gsm": "G3"},
        {"rep": 2, "timepoint_hr": 24, "dose_gy": 0.0, "gender": "male",   "age": 47, "gsm": "G4"},
    ]
    meta = pd.DataFrame(rows)
    result = resolve_donor_ids(meta)
    assert result.loc[result["gsm"] == "G1", "donor_id"].iloc[0] == "Donor_01"
    assert result.loc[result["gsm"] == "G2", "donor_id"].iloc[0] == "Donor_01"
    assert result.loc[result["gsm"] == "G3", "donor_id"].iloc[0] == "6hr_Donor_02"
    assert result.loc[result["gsm"] == "G4", "donor_id"].iloc[0] == "24hr_Donor_02"
