from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional


def setup_logger(name: str, *, log_file: Optional[Path] = None) -> logging.Logger:
    """
    Create a logger that writes to stdout and optionally to a file.
    Safe to call multiple times (won't duplicate handlers).
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # prevent duplicate handlers if called again
    if getattr(logger, "_job_analytics_configured", False):
        return logger

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)

    logger.propagate = False
    logger._job_analytics_configured = True  # type: ignore[attr-defined]
    return logger