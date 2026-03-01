from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict
import pandas as pd

from job_analytics.pipeline.context import PipelineContext


class AnalyticsModule(ABC):
    """
    Analytics modules return a dict of named datasets.
    Keys become output filenames.
    """

    name: str

    @abstractmethod
    def run(self, jobs_df: pd.DataFrame, ctx: PipelineContext) -> Dict[str, pd.DataFrame]:
        raise NotImplementedError