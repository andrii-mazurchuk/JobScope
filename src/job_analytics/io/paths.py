from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from job_analytics.config.schema import Config


@dataclass(frozen=True)
class RunPaths:
    run_id: str
    run_dir: Path
    raw_dir: Path
    processed_dir: Path
    runs_root: Path

    def raw_file_path(self, *, fmt: str) -> Path:
        ext = "csv" if fmt == "csv" else "parquet"
        return self.raw_dir / f"jobs_raw_{self.run_id}.{ext}"


def resolve_paths(cfg: Config, run_id: str) -> RunPaths:
    data_dir = cfg.output.data_dir
    raw_dir = data_dir / cfg.output.raw_subdir
    processed_dir = data_dir / cfg.output.processed_subdir
    runs_root = data_dir / cfg.output.runs_subdir
    run_dir = runs_root / f"run_{run_id}"

    return RunPaths(
        run_id=run_id,
        run_dir=run_dir,
        raw_dir=raw_dir,
        processed_dir=processed_dir,
        runs_root=runs_root,
    )   