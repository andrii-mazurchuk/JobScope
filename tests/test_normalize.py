import pandas as pd
from job_analytics.scraping.normalize import normalize_jobs_df


def test_normalize_adds_job_id_and_dedups():
    df = pd.DataFrame(
        [
            {"job_title": "Dev", "company_name": "A", "job_location": "PL", "job_description": "Python", "job_url": "x"},
            {"job_title": "Dev", "company_name": "A", "job_location": "PL", "job_description": "Python", "job_url": "x"},
            {"job_title": "Dev", "company_name": "A", "job_location": "PL", "job_description": "Python2", "job_url": "y"},
        ]
    )
    out = normalize_jobs_df(df)
    assert "job_id" in out.columns
    assert len(out) == 2  # one duplicate removed
    assert out["title"].iloc[0] == "Dev"
    assert out["company"].iloc[0] == "A"
    assert out["location"].iloc[0] == "PL"