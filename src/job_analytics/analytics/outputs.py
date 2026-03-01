from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd

from job_analytics.io.dataset import save_df
from job_analytics.pipeline.context import PipelineContext


def save_processed_outputs(
    outputs: Dict[str, pd.DataFrame],
    *,
    ctx: PipelineContext,
) -> Dict[str, Path]:
    """
    Save each dataset to data/processed as <name>_<runid>.<ext>.
    Returns dict: dataset_name -> path
    """
    fmt = ctx.cfg.output.processed_format
    ext = "csv" if fmt == "csv" else "parquet"

    ctx.paths.processed_dir.mkdir(parents=True, exist_ok=True)

    saved: Dict[str, Path] = {}
    for name, df in outputs.items():
        path = ctx.paths.processed_dir / f"{name}_{ctx.paths.run_id}.{ext}"
        save_df(df, path, fmt)
        saved[name] = path

    return saved