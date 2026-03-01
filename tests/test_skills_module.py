import pandas as pd
from job_analytics.analytics.skills import SkillsModule


class DummyCtx:
    # minimal stub used only because module signature expects ctx, but it isn't used
    pass


def test_skills_outputs():
    df = pd.DataFrame(
        [
            {"job_id": "1", "description": "Python, SQL, Docker"},
            {"job_id": "2", "description": "Java and Kubernetes on AWS"},
            {"job_id": "3", "description": "No tech mentioned"},
        ]
    )
    mod = SkillsModule({"top_n": 100, "case_sensitive": False})
    out = mod.run(df, DummyCtx())

    assert "skills_per_job" in out
    assert "skills_summary" in out

    per_job = out["skills_per_job"]
    assert "python" in per_job.columns
    assert per_job.loc[0, "python"] == 1

    summary = out["skills_summary"]
    assert (summary["job_count"] >= 0).all()