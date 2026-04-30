"""
tool1_ml/phase1_ingest.py — Data ingestion and donor identity resolution.

Responsibilities
----------------
1. Load GSE44201 from the local series matrix file (GEOparse).
2. Extract expression matrix (probes × samples) and sample metadata.
3. Resolve unambiguous donor_id for each sample across timepoints.
4. Download GPL6848 probe annotation (probe_id → gene_symbol).
5. Save three interim artifacts to data/interim/ as parquet files.

This module has NO side-effects on the CV pipeline — it only writes files.
All downstream phases read from data/interim/.
"""

import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from config.logging_setup import setup_logging
from config.settings import (
    DATA_INTERIM,
    DATA_RAW,
    DOSES,
    GEO_ACCESSION,
    MISSING_PROBE_THRESHOLD,
    N_DONORS,
    N_SAMPLES,
    PLATFORM,
    TIMEPOINTS,
)

warnings.filterwarnings("ignore")

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    import GEOparse

from loguru import logger

# ──────────────────────────────────────────────────────────────────────────────


def download_and_parse(geo_id: str, dest_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Load GEO series from local series matrix file and extract expression + metadata.

    Uses GEOparse, which checks ``dest_dir`` for an existing ``*_series_matrix.txt``
    file before downloading. The file at ``data/raw/`` is already present.

    Parameters
    ----------
    geo_id : str
        GEO accession, e.g. ``"GSE44201"``.
    dest_dir : Path
        Directory containing (or to receive) the series matrix file.

    Returns
    -------
    expr : pd.DataFrame
        Shape (n_probes, n_samples). Index = probe IDs, columns = GSM accessions.
        Values are float32 log2-transformed signal intensities.
    meta : pd.DataFrame
        One row per sample. Columns: gsm, dose_gy, timepoint_hr, rep,
        gender, age, title.
        ``donor_id`` is NOT yet set here; set by :func:`resolve_donor_ids`.

    Notes
    -----
    GEOparse emits INFO/WARNING logs to stdout; these are suppressed via the
    silent=True flag and the warnings filter above.
    """
    logger.info("Phase 1 — loading {} from {}", geo_id, dest_dir)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gse = GEOparse.get_GEO(geo=geo_id, destdir=str(dest_dir), silent=True)

    logger.info("GEO object loaded — {} samples", len(gse.gsms))

    # ── Expression matrix ────────────────────────────────────────────────────
    # pivot_samples returns a dict of feature DataFrames; we want "VALUE"
    pivoted = gse.pivot_samples("VALUE")
    expr = pivoted.astype(np.float32)
    logger.debug("Expression matrix shape: {}", expr.shape)

    # ── Sample metadata ───────────────────────────────────────────────────────
    rows = []
    for gsm_id, gsm in gse.gsms.items():
        chars = _parse_characteristics(gsm.metadata.get("characteristics_ch1", []))
        title = gsm.metadata.get("title", [""])[0]

        # Parse rep number from title: e.g. "ExVivoBlood_6hr_2Gy_rep1" → 1
        rep = _parse_rep_from_title(title)

        rows.append(
            {
                "gsm": gsm_id,
                "title": title,
                "dose_gy": chars.get("dose_gy"),
                "timepoint_hr": chars.get("timepoint_hr"),
                "rep": rep,
                "gender": chars.get("gender"),
                "age": chars.get("age"),
            }
        )

    meta = pd.DataFrame(rows)

    # ── Type coercion ─────────────────────────────────────────────────────────
    meta["dose_gy"] = pd.to_numeric(meta["dose_gy"], errors="coerce")
    meta["timepoint_hr"] = pd.to_numeric(meta["timepoint_hr"], errors="coerce").astype(
        pd.Int64Dtype()
    )
    meta["rep"] = pd.to_numeric(meta["rep"], errors="coerce").astype(pd.Int64Dtype())
    meta["age"] = pd.to_numeric(meta["age"], errors="coerce").astype(pd.Int64Dtype())
    meta["gender"] = meta["gender"].str.strip().str.lower()

    # Validate expected doses and timepoints
    found_doses = set(meta["dose_gy"].dropna().unique())
    expected_doses = set(DOSES)
    if not expected_doses.issubset(found_doses):
        logger.warning(
            "Expected doses {} but found {} in metadata", expected_doses, found_doses
        )

    logger.info(
        "Metadata parsed — {} samples, doses: {}, timepoints: {}",
        len(meta),
        sorted(found_doses),
        sorted(meta["timepoint_hr"].dropna().unique().tolist()),
    )
    return expr, meta


# ──────────────────────────────────────────────────────────────────────────────


def resolve_donor_ids(meta: pd.DataFrame) -> pd.DataFrame:
    """
    Assign unambiguous donor_id to each sample.

    Strategy
    --------
    For each rep number present in the dataset:
      - Find the (gender, age) tuple at 6hr samples and at 24hr samples.
      - If they match → same donor across both timepoints → assign
        ``donor_id = f"Donor_{rep:02d}"``.
      - If they differ → distinct donors → assign timepoint-prefixed IDs:
        ``f"6hr_Donor_{rep:02d}"`` and ``f"24hr_Donor_{rep:02d}"`` respectively.
      - If only one timepoint is present for a rep → assign the non-prefixed ID
        but log a WARNING.

    This per-rep check is the critical fix over the previous version, which
    incorrectly assumed rep numbers corresponded to the same donor at both
    timepoints globally.

    Parameters
    ----------
    meta : pd.DataFrame
        Output of :func:`download_and_parse`. Must contain columns:
        ``rep``, ``timepoint_hr``, ``gender``, ``age``.

    Returns
    -------
    meta : pd.DataFrame
        Same DataFrame with ``donor_id`` column added (in-place copy).

    Notes
    -----
    Logs a table at INFO level showing the full donor resolution outcome.
    Logs a WARNING for every rep where identity is ambiguous (gender/age mismatch).
    """
    logger.info("Phase 1 — resolving donor identities")

    meta = meta.copy()
    meta["donor_id"] = pd.NA

    resolution_log = []

    for rep in sorted(meta["rep"].dropna().unique()):
        rep = int(rep)
        rep_mask = meta["rep"] == rep

        # Collect (gender, age) per timepoint
        tp_profiles: dict[int, tuple] = {}
        for tp in [6, 24]:
            tp_rows = meta[rep_mask & (meta["timepoint_hr"] == tp)]
            if len(tp_rows) == 0:
                continue
            # Take mode in case of duplicate rows (shouldn't happen but defensive)
            g = tp_rows["gender"].mode().iloc[0] if len(tp_rows) > 0 else None
            a = tp_rows["age"].mode().iloc[0] if len(tp_rows) > 0 else None
            tp_profiles[tp] = (g, a)

        has_6hr = 6 in tp_profiles
        has_24hr = 24 in tp_profiles

        if has_6hr and has_24hr:
            g6, a6 = tp_profiles[6]
            g24, a24 = tp_profiles[24]
            same_donor = (g6 == g24) and (a6 == a24)

            if same_donor:
                did = f"Donor_{rep:02d}"
                meta.loc[rep_mask, "donor_id"] = did
                status = "SAME"
            else:
                # SCIENCE_REVIEW: Gender/age mismatch — split into separate donor IDs.
                # This prevents cross-timepoint leakage in the LODO loop when donors
                # are not definitively paired.
                logger.warning(
                    "Rep {} — gender/age MISMATCH (6hr: {}/{}, 24hr: {}/{}). "
                    "Assigning split donor IDs.",
                    rep, g6, a6, g24, a24,
                )
                did_6 = f"6hr_Donor_{rep:02d}"
                did_24 = f"24hr_Donor_{rep:02d}"
                meta.loc[rep_mask & (meta["timepoint_hr"] == 6), "donor_id"] = did_6
                meta.loc[rep_mask & (meta["timepoint_hr"] == 24), "donor_id"] = did_24
                status = "SPLIT"

            resolution_log.append(
                {
                    "rep": rep,
                    "6hr_gender": tp_profiles[6][0] if has_6hr else "—",
                    "6hr_age": tp_profiles[6][1] if has_6hr else "—",
                    "24hr_gender": tp_profiles[24][0] if has_24hr else "—",
                    "24hr_age": tp_profiles[24][1] if has_24hr else "—",
                    "status": status,
                    "resolved_id": did if same_donor else f"{did_6} / {did_24}",
                }
            )
        else:
            # Only one timepoint present for this rep — assign non-prefixed ID
            logger.warning(
                "Rep {} — only {} timepoint(s) found. Assigning non-prefixed ID.",
                rep,
                list(tp_profiles.keys()),
            )
            did = f"Donor_{rep:02d}"
            meta.loc[rep_mask, "donor_id"] = did
            resolution_log.append(
                {
                    "rep": rep,
                    "6hr_gender": tp_profiles.get(6, ("—",))[0],
                    "6hr_age": tp_profiles.get(6, ("—", "—"))[1],
                    "24hr_gender": tp_profiles.get(24, ("—",))[0],
                    "24hr_age": tp_profiles.get(24, ("—", "—"))[1],
                    "status": "SINGLE_TP",
                    "resolved_id": did,
                }
            )

    # ── Log resolution table ──────────────────────────────────────────────────
    if resolution_log:
        df_log = pd.DataFrame(resolution_log)
        logger.info(
            "Donor resolution complete:\n{}",
            df_log.to_string(index=False),
        )
    else:
        logger.warning("No rep entries found — donor_id resolution produced no output")

    n_unique = meta["donor_id"].nunique()
    logger.info(
        "Donor resolution summary — {} unique donor_ids assigned across {} samples",
        n_unique,
        len(meta),
    )

    return meta


# ──────────────────────────────────────────────────────────────────────────────


def load_probe_annotation(platform: str, dest_dir: Path) -> pd.DataFrame:
    """
    Download/load GPL6848 annotation and map probe IDs to gene symbols.

    Uses GEOparse to load the platform. Probes with no gene annotation are
    retained with ``gene_symbol = NaN`` — aggregation happens inside each CV
    fold (Phase 2), not here.

    Parameters
    ----------
    platform : str
        GEO platform accession, e.g. ``"GPL6848"``.
    dest_dir : Path
        Directory for platform file download/caching.

    Returns
    -------
    annotation : pd.DataFrame
        Columns: ``probe_id`` (str), ``gene_symbol`` (str or NaN).
        One row per probe in annotation table.

    Notes
    -----
    GPL6848 is the Agilent Whole Human Genome Oligo Microarray 4x44K.
    Gene symbol column is expected to be "GENE_SYMBOL" or "Gene Symbol" in
    the platform table. We try both and fall back gracefully.
    """
    logger.info("Phase 1 — loading platform annotation {}", platform)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        gpl = GEOparse.get_GEO(geo=platform, destdir=str(dest_dir), silent=True)

    table = gpl.table

    # ── Find gene symbol column ───────────────────────────────────────────────
    # GPL6848 uses "GENE_SYMBOL" in some versions
    gene_col = None
    for candidate in ["GENE_SYMBOL", "Gene Symbol", "gene_symbol", "GENE"]:
        if candidate in table.columns:
            gene_col = candidate
            break

    if gene_col is None:
        # SCIENCE_REVIEW: Gene symbol column not found by standard names.
        # Falling back to None — annotation will carry all-NaN gene_symbol.
        logger.warning(
            "Gene symbol column not found in GPL6848 table. "
            "Columns available: {}. "
            "Returning probe IDs with NaN gene_symbol.",
            list(table.columns),
        )
        annotation = pd.DataFrame(
            {"probe_id": table["ID"].astype(str), "gene_symbol": pd.NA}
        )
    else:
        annotation = pd.DataFrame(
            {
                "probe_id": table["ID"].astype(str),
                "gene_symbol": table[gene_col].replace("", pd.NA),
            }
        )
        # Probes with empty string → NaN
        annotation["gene_symbol"] = annotation["gene_symbol"].where(
            annotation["gene_symbol"].notna() & (annotation["gene_symbol"] != ""),
            other=pd.NA,
        )

    n_annotated = annotation["gene_symbol"].notna().sum()
    n_total = len(annotation)
    logger.info(
        "Probe annotation loaded — {}/{} probes have gene symbols ({:.1f}%)",
        n_annotated,
        n_total,
        100 * n_annotated / n_total if n_total > 0 else 0,
    )
    return annotation


# ──────────────────────────────────────────────────────────────────────────────


def run_ingestion() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Execute the full Phase 1 pipeline: download, parse, resolve, annotate, save.

    Saves three artifacts to ``data/interim/``:
    - ``expression_raw.parquet``: probes × samples, float32
    - ``metadata.parquet``: sample metadata with donor_id
    - ``probe_annotation.parquet``: probe_id → gene_symbol

    Returns
    -------
    expr : pd.DataFrame
    meta : pd.DataFrame
    annotation : pd.DataFrame
    """
    setup_logging()
    logger.info("=== Phase 1: Data Ingestion START ===")

    expr, meta = download_and_parse(GEO_ACCESSION, DATA_RAW)

    # ── Filter to spec timepoints (6hr, 24hr) ─────────────────────────────────
    # The real GSE44201 dataset contains a 48hr timepoint not mentioned in the
    # spec (which targets 50 samples = 5 doses × 2 timepoints × 5 donors).
    # We filter BEFORE donor resolution so that the rep-matching logic operates
    # only on samples we will actually use.
    before = len(meta)
    meta = meta[meta["timepoint_hr"].isin(TIMEPOINTS)].copy().reset_index(drop=True)
    logger.info(
        "Filtered to timepoints {} — {} → {} samples",
        TIMEPOINTS, before, len(meta),
    )

    # Keep only the GSM columns that remain in meta
    keep_gsms = meta["gsm"].tolist()
    expr = expr[[c for c in keep_gsms if c in expr.columns]]
    logger.debug("Expression matrix after timepoint filter: {}", expr.shape)

    meta = resolve_donor_ids(meta)
    annotation = load_probe_annotation(PLATFORM, DATA_RAW)

    # ── Validate ──────────────────────────────────────────────────────────────
    assert len(meta) == N_SAMPLES, (
        f"Expected {N_SAMPLES} samples, got {len(meta)}"
    )
    n_donors = meta["donor_id"].nunique()
    if n_donors != N_DONORS:
        logger.warning(
            "Expected {} unique donors, resolved {}. "
            "Some reps may have been split due to gender/age mismatch.",
            N_DONORS, n_donors,
        )
    assert expr.shape[1] == N_SAMPLES, (
        f"Expression matrix columns ({expr.shape[1]}) ≠ N_SAMPLES ({N_SAMPLES})"
    )

    # ── Save ──────────────────────────────────────────────────────────────────
    DATA_INTERIM.mkdir(parents=True, exist_ok=True)

    expr_path = DATA_INTERIM / "expression_raw.parquet"
    meta_path = DATA_INTERIM / "metadata.parquet"
    ann_path = DATA_INTERIM / "probe_annotation.parquet"

    expr.to_parquet(expr_path)
    meta.to_parquet(meta_path, index=False)
    annotation.to_parquet(ann_path, index=False)

    logger.info("Saved expression_raw.parquet  — shape {}", expr.shape)
    logger.info("Saved metadata.parquet        — {} rows", len(meta))
    logger.info("Saved probe_annotation.parquet — {} rows", len(annotation))
    logger.info("=== Phase 1: Data Ingestion COMPLETE ===")

    return expr, meta, annotation


# ──────────────────────────────────────────────────────────────────────────────
# Private helpers
# ──────────────────────────────────────────────────────────────────────────────


def _parse_characteristics(chars: list[str]) -> dict:
    """
    Parse GEO characteristics_ch1 list into a structured dict.

    Parameters
    ----------
    chars : list[str]
        E.g. ``['gender: male', 'age: 39 years', 'time: 6hr', 'treatment: 2Gy']``

    Returns
    -------
    dict with keys: 'gender', 'age', 'timepoint_hr', 'dose_gy'
    """
    result = {}
    for item in chars:
        if ":" not in item:
            continue
        key, _, val = item.partition(":")
        key = key.strip().lower()
        val = val.strip()

        if key == "gender":
            result["gender"] = val.lower()
        elif key == "age":
            # "39 years" → 39
            m = re.search(r"(\d+)", val)
            result["age"] = int(m.group(1)) if m else None
        elif key == "time":
            # "6hr" → 6
            m = re.search(r"(\d+)", val)
            result["timepoint_hr"] = int(m.group(1)) if m else None
        elif key == "treatment":
            # "2Gy" or "0Gy" or "0.5Gy"
            m = re.search(r"([\d.]+)\s*[Gg][Yy]", val)
            result["dose_gy"] = float(m.group(1)) if m else None

    return result


def _parse_rep_from_title(title: str) -> int | None:
    """
    Extract rep number from GEO sample title.

    Parameters
    ----------
    title : str
        E.g. ``"ExVivoBlood_6hr_2Gy_rep1"`` → 1

    Returns
    -------
    int or None
    """
    m = re.search(r"rep(\d+)", title, re.IGNORECASE)
    return int(m.group(1)) if m else None


# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_ingestion()
