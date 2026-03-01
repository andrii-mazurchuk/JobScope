from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Tuple

import pandas as pd

from job_analytics.pipeline.context import PipelineContext
from .base import AnalyticsModule


_DEFAULT_SKILLS: List[Tuple[str, List[str]]] = [
    # skill_name, aliases/patterns (regex-safe terms allowed)
    ("python", ["python"]),
    ("java", ["java"]),
    ("javascript", ["javascript", "js"]),
    ("typescript", ["typescript", "ts"]),
    ("csharp", ["c#", "csharp", "c\\s*sharp"]),
    ("cpp", ["c\\+\\+", "cpp"]),
    ("sql", ["sql", "postgresql", "mysql", "mssql", "sql server"]),
    ("aws", ["aws", "amazon web services"]),
    ("azure", ["azure"]),
    ("gcp", ["gcp", "google cloud"]),
    ("docker", ["docker"]),
    ("kubernetes", ["kubernetes", "k8s"]),
    ("linux", ["linux"]),
    ("git", ["git", "github", "gitlab"]),
    ("rest", ["rest", "rest api", "api"]),
    ("spark", ["spark", "pyspark"]),
    ("airflow", ["airflow"]),
    ("ml", ["machine learning", "\\bml\\b"]),
    ("data engineering", ["data engineer", "data engineering"]),
]


def _compile_patterns(skills: List[Tuple[str, List[str]]], case_sensitive: bool) -> Dict[str, re.Pattern]:
    flags = 0 if case_sensitive else re.IGNORECASE
    compiled: Dict[str, re.Pattern] = {}
    for skill, aliases in skills:
        # Word boundaries when possible; keep regex-compatible aliases as-is
        parts = []
        for a in aliases:
            a = a.strip()
            if not a:
                continue
            # if alias already contains regex special escapes or boundaries, respect it
            if any(ch in a for ch in ["\\b", "\\s", "+", "#", "|", "(", ")", "[", "]"]):
                parts.append(a)
            else:
                parts.append(rf"\b{re.escape(a)}\b")
        if not parts:
            continue
        combined = "|".join(parts)
        compiled[skill] = re.compile(combined, flags)
    return compiled


class SkillsModule(AnalyticsModule):
    name = "skills"

    def __init__(self, cfg: Dict):
        self.top_n = int(cfg.get("top_n", 30))
        self.case_sensitive = bool(cfg.get("case_sensitive", False))

        # allow config override:
        # analytics.modules.skills.custom_skills: [{name: "rust", aliases:["rust"]}, ...]
        custom = cfg.get("custom_skills", [])
        skills = list(_DEFAULT_SKILLS)
        if isinstance(custom, list):
            for item in custom:
                if isinstance(item, dict) and isinstance(item.get("name"), str) and isinstance(item.get("aliases"), list):
                    skills.append((item["name"], [str(x) for x in item["aliases"]]))

        self.patterns = _compile_patterns(skills, self.case_sensitive)

    def run(self, jobs_df: pd.DataFrame, ctx: PipelineContext) -> Dict[str, pd.DataFrame]:
        if jobs_df.empty:
            return {
                "skills_per_job": pd.DataFrame(),
                "skills_summary": pd.DataFrame(),
            }

        if "description" not in jobs_df.columns:
            raise ValueError("SkillsModule requires column 'description' in jobs dataset")
        if "job_id" not in jobs_df.columns:
            raise ValueError("SkillsModule requires column 'job_id' in jobs dataset")

        desc = jobs_df["description"].fillna("").astype(str)

        # skills_per_job: job_id + boolean flags + skill_count
        per_job = pd.DataFrame({"job_id": jobs_df["job_id"].astype(str)})

        counts = Counter()
        for skill, pat in self.patterns.items():
            present = desc.apply(lambda x: bool(pat.search(x)))
            per_job[skill] = present.astype(int)
            counts[skill] += int(present.sum())

        per_job["skill_hits"] = per_job.drop(columns=["job_id"]).sum(axis=1)

        # skills_summary: top N
        total_jobs = len(jobs_df)
        rows = []
        for skill, cnt in counts.most_common():
            rows.append(
                {
                    "skill": skill,
                    "job_count": cnt,
                    "share": (cnt / total_jobs) if total_jobs else 0.0,
                }
            )

        summary = pd.DataFrame(rows)
        if not summary.empty:
            summary = summary.sort_values(["job_count", "skill"], ascending=[False, True]).reset_index(drop=True)
            summary = summary.head(self.top_n)

        return {
            "skills_per_job": per_job,
            "skills_summary": summary,
        }