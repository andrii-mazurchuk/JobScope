from __future__ import annotations

import sys
from job_analytics.pipeline import run_pipeline


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python -m job_analytics <config.yaml>")
        raise SystemExit(2)

    config_path = sys.argv[1]
    res = run_pipeline(config_path)
    print(f"Saved raw dataset: {res.raw_path}")
    for name, p in res.processed_paths.items():
        print(f"Saved processed dataset {name}: {p}")


if __name__ == "__main__":
    main()