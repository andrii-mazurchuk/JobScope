from __future__ import annotations

DEFAULT_CONFIG: dict = {
    "search": {
        "site_name": ["indeed"],
        "location": "Poland",
        "results_wanted": 50,
        "hours_old": 72,
        "is_remote": False,
        "proxies": [],
    },
    "output": {
        "data_dir": "data",
        "raw_subdir": "raw",
        "processed_subdir": "processed",
        "runs_subdir": "runs",
        "raw_format": "csv",         # csv | parquet
        "processed_format": "csv",   # csv | parquet
        "per_title_csv": False,
    },
    "analytics": {
        "enabled": ["skills"],
        "modules": {
            "skills": {
                "catalog": "software_engineering",
                "top_n": 30,
                "case_sensitive": False,
            }
        },
    },
}