from __future__ import annotations

from typing import Dict, List

import pandas as pd

from job_analytics.pipeline.context import PipelineContext
from .base import AnalyticsModule
from .skills import SkillsModule


def _build_modules(ctx: PipelineContext) -> List[AnalyticsModule]:
    """
    Register analytics modules here. Later you can add new modules easily.
    """
    enabled = set(ctx.cfg.analytics.enabled)

    modules: List[AnalyticsModule] = []
    if "skills" in enabled:
        skills_cfg = ctx.cfg.analytics.modules.get("skills", {})
        modules.append(SkillsModule(skills_cfg))

    return modules


def run_analytics(jobs_df: pd.DataFrame, ctx: PipelineContext) -> Dict[str, pd.DataFrame]:
    """
    Run all enabled modules and combine their outputs.
    If two modules output same dataset name, raises error.
    """
    modules = _build_modules(ctx)
    ctx.logger.info("Analytics enabled: %s", [m.name for m in modules])

    combined: Dict[str, pd.DataFrame] = {}
    for module in modules:
        ctx.logger.info("Running analytics module: %s", module.name)
        outputs = module.run(jobs_df, ctx)

        for dataset_name, df in outputs.items():
            if dataset_name in combined:
                raise RuntimeError(
                    f"Duplicate output dataset name {dataset_name!r} "
                    f"from module {module.name!r}"
                )
            combined[dataset_name] = df

        ctx.logger.info("Module %s produced: %s", module.name, list(outputs.keys()))

    return combined