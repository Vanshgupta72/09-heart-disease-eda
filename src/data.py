"""Dataset loading and quality checks."""
from __future__ import annotations

from pathlib import Path
import csv
import pandas as pd


def load_dataset(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {path}. Place heart.csv in data/ or pass --data PATH."
        )
    try:
        # pandas may silently rename duplicate CSV headers (e.g. age,age -> age,age.1).
        # Inspect the raw header first so the source schema is not silently altered.
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            header = next(csv.reader(handle), [])
        normalized_header = [str(column).strip() for column in header]
        if len(normalized_header) != len(set(normalized_header)):
            duplicates = sorted({name for name in normalized_header if normalized_header.count(name) > 1})
            raise ValueError(f"Duplicate column names after trimming whitespace found: {duplicates}")
        frame = pd.read_csv(path)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Could not read CSV dataset: {exc}") from exc
    if frame.empty:
        raise ValueError("Dataset is empty.")
    if frame.columns.duplicated().any():
        duplicates = frame.columns[frame.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate column names found: {duplicates}")
    frame.columns = [str(column).strip() for column in frame.columns]
    if frame.columns.duplicated().any():
        duplicates = frame.columns[frame.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate column names after trimming whitespace: {duplicates}")
    if not frame.columns.tolist():
        raise ValueError("Dataset has no columns.")
    return frame


def clean_dataset(frame: pd.DataFrame):
    """Return a copy with exact duplicate rows removed and a compact audit."""
    if frame.empty:
        raise ValueError("Cannot analyze an empty dataset.")
    cleaned = frame.copy()
    before = len(cleaned)
    duplicate_count = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    audit = {
        "rows_before": before,
        "rows_after": len(cleaned),
        "duplicate_rows_removed": duplicate_count,
        "missing_cells": int(cleaned.isna().sum().sum()),
        "columns_with_missing_values": int(cleaned.isna().any().sum()),
    }
    return cleaned, audit


def infer_column_types(frame: pd.DataFrame):
    """Separate numeric and categorical columns without assuming a specific dataset schema."""
    numeric = frame.select_dtypes(include="number").columns.tolist()
    categorical = [c for c in frame.columns if c not in numeric]
    return numeric, categorical
