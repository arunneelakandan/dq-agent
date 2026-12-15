"""Pure-pandas data-quality checks. No LLM or network needed, so they are unit-testable."""
from pathlib import Path

import pandas as pd

DATA_DIR = (Path(__file__).resolve().parent.parent / "data").resolve()


def load_csv(file_name: str) -> pd.DataFrame:
    """Load a CSV from the data/ directory only (blocks path traversal)."""
    path = (DATA_DIR / file_name).resolve()
    if DATA_DIR not in path.parents:
        raise ValueError("File must be inside the data/ directory.")
    if not path.exists():
        raise FileNotFoundError(f"{file_name} not found in data/.")
    return pd.read_csv(path)


def profile(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "columns": {c: str(t) for c, t in df.dtypes.items()},
        "null_counts": {c: int(n) for c, n in df.isna().sum().items() if n > 0},
    }


def find_duplicates(df: pd.DataFrame, key_columns: list[str] | None = None) -> dict:
    subset = key_columns or None
    dup = df[df.duplicated(subset=subset, keep=False)]
    return {
        "duplicate_rows": int(df.duplicated(subset=subset).sum()),
        "example_row_indexes": [int(i) for i in dup.index[:10]],
    }


def find_outliers(df: pd.DataFrame, column: str, iqr_factor: float = 1.5) -> dict:
    if column not in df.columns:
        raise KeyError(f"Column '{column}' not found.")
    s = pd.to_numeric(df[column], errors="coerce").dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - iqr_factor * iqr, q3 + iqr_factor * iqr
    bad = s[(s < low) | (s > high)]
    return {
        "column": column,
        "lower_bound": float(low),
        "upper_bound": float(high),
        "outlier_count": int(len(bad)),
        "example_values": [float(v) for v in bad.head(5)],
    }


def check_allowed_values(df: pd.DataFrame, column: str, allowed: list[str]) -> dict:
    if column not in df.columns:
        raise KeyError(f"Column '{column}' not found.")
    invalid = df[~df[column].isna() & ~df[column].astype(str).isin(allowed)]
    return {
        "column": column,
        "invalid_count": int(len(invalid)),
        "invalid_values": sorted(invalid[column].astype(str).unique().tolist())[:10],
    }
