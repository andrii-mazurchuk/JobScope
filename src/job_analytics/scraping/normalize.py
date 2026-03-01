from __future__ import annotations

import pandas as pd

from job_analytics.utils.hashing import stable_hash


# Common column names JobSpy may provide (varies by site)
_CANONICAL_MAP = {
    "job_url": "url",
    "job_url_direct": "url_direct",
    "company_name": "company",
    "job_title": "title",
    "job_location": "location",
    "job_description": "description",
    "date_posted": "posted_at",
}


_REQUIRED_COLUMNS = ["title", "company", "location", "description"]


def normalize_jobs_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize columns, ensure required fields exist, create job_id, deduplicate.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    out = df.copy()

    # Rename known fields into canonical names (only if present)
    rename = {k: v for k, v in _CANONICAL_MAP.items() if k in out.columns}
    if rename:
        out = out.rename(columns=rename)

    # Ensure required columns exist (fill missing with "")
    for col in _REQUIRED_COLUMNS:
        if col not in out.columns:
            out[col] = ""

    # Clean strings
    for col in ["title", "company", "location"]:
        out[col] = out[col].astype(str).fillna("").str.strip()

    # Description can be large; keep as string
    out["description"] = out["description"].astype(str).fillna("")

    # Prefer url if available for identity
    url_col = "url" if "url" in out.columns else None
    if url_col:
        url_series = out[url_col].astype(str).fillna("").str.strip()
    else:
        url_series = pd.Series([""] * len(out))

    # Create stable job_id
    out["job_id"] = [
        stable_hash(u, t, c, l)
        for u, t, c, l in zip(
            url_series.tolist(),
            out["title"].tolist(),
            out["company"].tolist(),
            out["location"].tolist(),
            strict=False,
        )
    ]

    # Drop exact duplicates by job_id (keep first)
    out = out.drop_duplicates(subset=["job_id"], keep="first").reset_index(drop=True)

    return out