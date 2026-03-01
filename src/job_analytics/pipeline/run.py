from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Dict

import pandas as pd

from job_analytics.config import load_config
from job_analytics.io.logging import setup_logger
from job_analytics.io.paths import resolve_paths, RunPaths
from job_analytics.scraping import scrape_jobs_df, normalize_jobs_df, save_run_artifacts
from job_analytics.utils.time import make_run_id
from .context import PipelineContext

from job_analytics.analytics.registry import run_analytics
from job_analytics.analytics.outputs import save_processed_outputs


@dataclass(frozen=True)
class PipelineResult:
    ctx: PipelineContext
    raw_path: Path
    jobs_df: pd.DataFrame
    processed_paths: Dict[str, Path]


def build_context(config_path: str | Path, *, run_id: Optional[str] = None) -> PipelineContext:
    cfg = load_config(config_path)
    rid = run_id or make_run_id()
    paths: RunPaths = resolve_paths(cfg, rid)

    paths.run_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logger("job_analytics", log_file=paths.run_dir / "run.log")

    logger.info("Loaded config: %s", Path(config_path).resolve())
    logger.info("Run id: %s", rid)
    logger.info("Data dir: %s", cfg.output.data_dir)

    return PipelineContext(cfg=cfg, paths=paths, logger=logger)


def run_pipeline(config_path: str | Path, *, run_id: Optional[str] = None) -> PipelineResult:
    """
    Full pipeline (Stage 5):
    config → scrape → normalize → save raw → run analytics → save processed datasets
    """
    ctx = build_context(config_path, run_id=run_id)

    # 1) scrape + normalize
    ctx.logger.info("Starting scrape: sites=%s titles=%d location=%r",
                    ctx.cfg.search.site_name, len(ctx.cfg.titles), ctx.cfg.search.location)

    raw_df = scrape_jobs_df(ctx.cfg)
    ctx.logger.info("Scrape complete. Rows before normalize: %d", len(raw_df))

    jobs_df = normalize_jobs_df(raw_df)
    ctx.logger.info("Normalize complete. Rows after dedup: %d", len(jobs_df))

    # 2) save raw + run artifacts
    raw_path = save_run_artifacts(cfg=ctx.cfg, paths=ctx.paths, raw_df=jobs_df)
    ctx.logger.info("Saved raw dataset: %s", raw_path)

    # 3) run analytics
    outputs = run_analytics(jobs_df, ctx)

    # 4) save processed datasets
    processed_paths = save_processed_outputs(outputs, ctx=ctx)
    for name, path in processed_paths.items():
        ctx.logger.info("Saved processed dataset '%s': %s", name, path)

    ctx.logger.info("Pipeline done. Raw=%s Processed=%d", raw_path, len(processed_paths))
    return PipelineResult(ctx=ctx, raw_path=raw_path, jobs_df=jobs_df, processed_paths=processed_paths)