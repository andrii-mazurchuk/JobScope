from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import yaml
import pandas as pd

from job_analytics.config.schema import Config
from job_analytics.io.dataset import save_df
from job_analytics.io.paths import RunPaths


def _serialize_config_for_run(cfg: Config) -> Dict[str, Any]:
    """
    Convert Config (dataclasses) into a simple dict for saving to YAML.
    """
    return {
        "search": {
            "site_name": cfg.search.site_name,
            "location": cfg.search.location,
            "results_wanted": cfg.search.results_wanted,
            "hours_old": cfg.search.hours_old,
            "is_remote": cfg.search.is_remote,
            "proxies": cfg.search.proxies,
        },
        "titles": cfg.titles,
        "output": {
            "data_dir": str(cfg.output.data_dir),
            "raw_subdir": cfg.output.raw_subdir,
            "processed_subdir": cfg.output.processed_subdir,
            "runs_subdir": cfg.output.runs_subdir,
            "raw_format": cfg.output.raw_format,
            "processed_format": cfg.output.processed_format,
            "per_title_csv": cfg.output.per_title_csv,
        },
        "analytics": {
            "enabled": cfg.analytics.enabled,
            "modules": cfg.analytics.modules,
        },
    }


def save_run_artifacts(
    *,
    cfg: Config,
    paths: RunPaths,
    raw_df: pd.DataFrame,
) -> Path:
    """
    Saves:
    - raw dataset into data/raw/ as ONE file (jobs_raw_<runid>.<ext>)
    - run folder data/runs/run_<runid>/ with config_used.yaml + metadata.json

    Returns path to raw file.
    """
    # Ensure dirs exist
    paths.raw_dir.mkdir(parents=True, exist_ok=True)
    paths.processed_dir.mkdir(parents=True, exist_ok=True)
    paths.run_dir.mkdir(parents=True, exist_ok=True)

    raw_path = paths.raw_file_path(fmt=cfg.output.raw_format)
    save_df(raw_df, raw_path, cfg.output.raw_format)

    # Save config used
    config_used = _serialize_config_for_run(cfg)
    (paths.run_dir / "config_used.yaml").write_text(
        yaml.safe_dump(config_used, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    # Save metadata
    metadata = {
        "run_id": paths.run_id,
        "raw_file": str(raw_path),
        "job_count": int(len(raw_df)),
        "columns": list(raw_df.columns),
    }
    (paths.run_dir / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return raw_path