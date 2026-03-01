from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import pandas as pd
import typer

from job_analytics.config import load_config
from job_analytics.io.dataset import save_df
from job_analytics.io.paths import resolve_paths
from job_analytics.io.logging import setup_logger
from job_analytics.pipeline.context import PipelineContext
from job_analytics.utils.time import make_run_id

from job_analytics.scraping import scrape_jobs_df, normalize_jobs_df, save_run_artifacts
from job_analytics.analytics.registry import run_analytics
from job_analytics.analytics.outputs import save_processed_outputs

app = typer.Typer(add_completion=False, help="Job analytics pipeline built on JobSpy.")


def _ensure_file(path: Path, desc: str) -> None:
    if not path.exists():
        raise typer.BadParameter(f"{desc} not found: {path}")


def _ctx_from_config(config_path: Path, run_id: Optional[str]) -> PipelineContext:
    cfg = load_config(config_path)
    rid = run_id or make_run_id()
    paths = resolve_paths(cfg, rid)
    paths.run_dir.mkdir(parents=True, exist_ok=True)
    logger = setup_logger("job_analytics", log_file=paths.run_dir / "run.log")
    logger.info("Loaded config: %s", config_path.resolve())
    logger.info("Run id: %s", rid)
    return PipelineContext(cfg=cfg, paths=paths, logger=logger)


def _load_raw_dataset(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    if path.suffix.lower() == ".parquet":
        try:
            return pd.read_parquet(path)
        except ImportError as e:
            raise RuntimeError(
                "Reading parquet requires 'pyarrow'. Install with: pip install -e '.[parquet]'"
            ) from e
    raise ValueError(f"Unsupported raw dataset format: {path.suffix}")


@app.command()
def run(
    config: Path = typer.Option(..., "-c", "--config", help="Path to config.yaml"),
    run_id: Optional[str] = typer.Option(None, "--run-id", help="Override run id (advanced)."),
) -> None:
    """
    Run the full pipeline: config → scrape → save raw → analytics → save processed.
    """
    try:
        _ensure_file(config, "Config file")
        ctx = _ctx_from_config(config, run_id)

        # scrape
        ctx.logger.info("Starting full pipeline (run)")
        raw_df = scrape_jobs_df(ctx.cfg)
        ctx.logger.info("Scrape complete. Rows before normalize: %d", len(raw_df))

        jobs_df = normalize_jobs_df(raw_df)
        ctx.logger.info("Normalize complete. Rows after dedup: %d", len(jobs_df))

        raw_path = save_run_artifacts(cfg=ctx.cfg, paths=ctx.paths, raw_df=jobs_df)

        # analytics
        outputs = run_analytics(jobs_df, ctx)
        processed_paths = save_processed_outputs(outputs, ctx=ctx)

        # print summary to user
        typer.echo(f"✅ Run ID: {ctx.paths.run_id}")
        typer.echo(f"📄 Raw dataset: {raw_path}")
        typer.echo(f"📁 Run folder: {ctx.paths.run_dir}")
        for name, p in processed_paths.items():
            typer.echo(f"📊 Processed [{name}]: {p}")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(code=1)


@app.command()
def scrape(
    config: Path = typer.Option(..., "-c", "--config", help="Path to config.yaml"),
    run_id: Optional[str] = typer.Option(None, "--run-id", help="Override run id (advanced)."),
) -> None:
    """
    Scrape only: config → scrape → save ONE raw dataset + run metadata.
    """
    try:
        _ensure_file(config, "Config file")
        ctx = _ctx_from_config(config, run_id)

        ctx.logger.info("Starting scrape-only")
        raw_df = scrape_jobs_df(ctx.cfg)
        ctx.logger.info("Scrape complete. Rows before normalize: %d", len(raw_df))

        jobs_df = normalize_jobs_df(raw_df)
        ctx.logger.info("Normalize complete. Rows after dedup: %d", len(jobs_df))

        raw_path = save_run_artifacts(cfg=ctx.cfg, paths=ctx.paths, raw_df=jobs_df)

        typer.echo(f"✅ Run ID: {ctx.paths.run_id}")
        typer.echo(f"📄 Raw dataset: {raw_path}")
        typer.echo(f"📁 Run folder: {ctx.paths.run_dir}")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(code=1)


@app.command()
def analyze(
    config: Path = typer.Option(..., "-c", "--config", help="Path to config.yaml"),
    input: Path = typer.Option(..., "--input", help="Path to raw dataset (csv/parquet)."),
    run_id: Optional[str] = typer.Option(None, "--run-id", help="Override run id (advanced)."),
    save_copy_of_input: bool = typer.Option(
        True, "--save-copy/--no-save-copy",
        help="If enabled, copy the input raw dataset into this run's raw folder for reproducibility."
    ),
) -> None:
    """
    Analyze only: load existing raw dataset → analytics → save processed datasets (new run folder).
    """
    try:
        _ensure_file(config, "Config file")
        _ensure_file(input, "Input dataset")

        ctx = _ctx_from_config(config, run_id)
        ctx.logger.info("Starting analyze-only on input: %s", input.resolve())

        jobs_df = _load_raw_dataset(input)

        # ensure normalize expectations for analytics:
        if "job_id" not in jobs_df.columns:
            # If user passed non-normalized data, try to normalize lightly
            jobs_df = normalize_jobs_df(jobs_df)

        # optionally copy raw file to this run
        if save_copy_of_input:
            fmt = ctx.cfg.output.raw_format
            # keep same extension as input to avoid surprises
            # but if input is parquet and cfg raw_format is csv, we still keep cfg raw_format
            raw_path = ctx.paths.raw_file_path(fmt=fmt)
            save_df(jobs_df, raw_path, fmt)
            ctx.logger.info("Saved copy of input raw dataset: %s", raw_path)

        outputs = run_analytics(jobs_df, ctx)
        processed_paths = save_processed_outputs(outputs, ctx=ctx)

        typer.echo(f"✅ Run ID: {ctx.paths.run_id}")
        typer.echo(f"📁 Run folder: {ctx.paths.run_dir}")
        for name, p in processed_paths.items():
            typer.echo(f"📊 Processed [{name}]: {p}")

    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()