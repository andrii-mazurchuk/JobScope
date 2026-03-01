from __future__ import annotations

from dataclasses import dataclass
import logging

from job_analytics.config.schema import Config
from job_analytics.io.paths import RunPaths


@dataclass(frozen=True)
class PipelineContext:
    cfg: Config
    paths: RunPaths
    logger: logging.Logger