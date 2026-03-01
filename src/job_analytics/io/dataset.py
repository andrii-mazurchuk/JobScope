from __future__ import annotations

from pathlib import Path
import pandas as pd


def save_df(df: pd.DataFrame, path: Path, fmt: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if fmt == "csv":
        df.to_csv(path, index=False)
        return

    if fmt == "parquet":
        try:
            df.to_parquet(path, index=False)
        except ImportError as e:
            raise RuntimeError(
                "Parquet output requires 'pyarrow'. Install with: pip install -e '.[parquet]'"
            ) from e
        return

    raise ValueError(f"Unsupported format: {fmt!r} (expected 'csv' or 'parquet')")