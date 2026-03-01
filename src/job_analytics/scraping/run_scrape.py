from __future__ import annotations

from pathlib import Path

from job_analytics.config import load_config
from job_analytics.io.paths import resolve_paths
from job_analytics.utils.time import make_run_id
from job_analytics.scraping import scrape_jobs_df, normalize_jobs_df, save_run_artifacts


def run_scrape(config_path: str | Path) -> Path:
    cfg = load_config(config_path)
    run_id = make_run_id()
    paths = resolve_paths(cfg, run_id)

    raw = scrape_jobs_df(cfg)
    norm = normalize_jobs_df(raw)

    raw_path = save_run_artifacts(cfg=cfg, paths=paths, raw_df=norm)
    return raw_path