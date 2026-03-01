from __future__ import annotations

from typing import List
import pandas as pd

from job_analytics.config.schema import Config
from job_analytics.utils.time import utc_now_iso


def scrape_jobs_df(cfg: Config) -> pd.DataFrame:
    """
    Scrape jobs across titles × sites using JobSpy and return ONE combined DataFrame.

    Notes:
    - This function imports jobspy lazily so tests can run without scraping.
    - It adds metadata columns: search_title, source_site, scraped_at
    """
    try:
        from jobspy import scrape_jobs  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "Failed to import JobSpy. Ensure dependency 'python-jobspy' is installed."
        ) from e

    all_frames: List[pd.DataFrame] = []
    scraped_at = utc_now_iso()

    # JobSpy supports site_name=str or list; we pass one site at a time for metadata clarity.
    for site in cfg.search.site_name:
        for title in cfg.titles:
            df = scrape_jobs(
                site_name=site,
                search_term=title,
                location=cfg.search.location,
                results_wanted=cfg.search.results_wanted,
                hours_old=cfg.search.hours_old,
                is_remote=cfg.search.is_remote,
                proxies=cfg.search.proxies if cfg.search.proxies else None,
            )

            if df is None or df.empty:
                continue

            df = df.copy()
            df["search_title"] = title
            df["source_site"] = site
            df["scraped_at"] = scraped_at
            all_frames.append(df)

    if not all_frames:
        return pd.DataFrame()

    return pd.concat(all_frames, ignore_index=True)