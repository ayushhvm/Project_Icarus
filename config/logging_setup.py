"""
Logging setup for the radiation biodosimetry project.

All modules import the logger from here — never configure loguru elsewhere.
Calling setup_logging() is idempotent across repeated imports.
"""

import sys
from pathlib import Path

from loguru import logger


def setup_logging(log_dir: str = "logs", level: str = "DEBUG") -> None:
    """
    Configure global logging for the radiation project.

    Sets up two sinks:
      - stderr: INFO and above, human-readable with colour
      - rotating file: DEBUG and above, machine-parseable

    Safe to call multiple times — existing handlers are removed first.

    Parameters
    ----------
    log_dir : str
        Directory where log files are written. Created if absent.
    level : str
        Minimum log level for the file sink. Default ``'DEBUG'``.

    Notes
    -----
    All production code should call ``setup_logging()`` once at entry-point
    (e.g. ``phase2_cv_pipeline.__main__`` or ``streamlit_app.py``).
    Unit tests call it in ``conftest.py``.
    """
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    # Remove all previously configured handlers so setup is idempotent.
    logger.remove()

    # ── Sink 1: stderr — INFO and above, human-readable ──────────────────────
    logger.add(
        sys.stderr,
        level="INFO",
        format=(
            "<green>{time:HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan> - {message}"
        ),
        colorize=True,
    )

    # ── Sink 2: rotating file — DEBUG and above, machine-parseable ───────────
    logger.add(
        str(log_path / "pipeline_{time:YYYY-MM-DD}.log"),
        level=level,
        rotation="50 MB",
        retention="10 days",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} - {message}",
        encoding="utf-8",
    )

    logger.info("Logging initialised — file sink: {}/pipeline_<date>.log", log_dir)


# ─── Logging convention reference (do not remove) ────────────────────────────
# | Event type                  | Level   | Example                                            |
# |-----------------------------|---------|-----------------------------------------------------|
# | Phase start/end             | INFO    | logger.info("Phase 3 DE — fold 4/10 started")      |
# | Key shape/count             | DEBUG   | logger.debug(f"Training genes after filter: {n}")   |
# | Approximation or heuristic  | WARNING | logger.warning("Beer-Lambert applied — approx")     |
# | Data quality issue          | WARNING | logger.warning(f"Probe {pid} has {pct:.1f}% miss") |
# | Unresolvable ambiguity      | ERROR   | # SCIENCE_REVIEW: assumption made here              |
# | Checkpoint passed           | INFO    | logger.info("CHECKPOINT Phase N passed")            |
