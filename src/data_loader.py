"""Dataset loading, schema validation, and exploratory statistics for KrishiMitra AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import (
    DATASET_SOURCES,
    EXPECTED_COLUMNS,
    EXPECTED_FEATURES,
    PROCESSED_STATS_PATH,
    RAW_DATA_PATH,
    TARGET_COLUMN,
)


class DatasetValidationError(ValueError):
    """Raised when the dataset fails schema, type, or integrity validation."""


def get_missing_dataset_message(path: Path = RAW_DATA_PATH) -> str:
    """Return actionable manual download instructions when the CSV is absent."""
    return (
        f"Dataset file not found at: {path}\n\n"
        "Please download the public Crop Recommendation Dataset CSV manually from one of:\n"
        f"  1. Kaggle: {DATASET_SOURCES['primary_kaggle']}\n"
        f"  2. Hugging Face: {DATASET_SOURCES['huggingface_mirror']}\n\n"
        f"Save the CSV file as `{path}` with columns: {', '.join(EXPECTED_COLUMNS)}."
    )


def load_raw_dataset(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw Crop Recommendation CSV from disk."""
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(get_missing_dataset_message(csv_path))
    if csv_path.stat().st_size == 0:
        raise DatasetValidationError(f"Dataset file at {csv_path} is empty.")
    return pd.read_csv(csv_path)


def _compute_iqr_outliers(series: pd.Series) -> dict[str, Any]:
    """Count mild (1.5 * IQR) outliers for a numeric feature series."""
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outlier_count = int(((series < lower) | (series > upper)).sum())
    return {
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr, 4),
        "lower_fence": round(lower, 4),
        "upper_fence": round(upper, 4),
        "outlier_count": outlier_count,
    }


def validate_dataset(
    df: pd.DataFrame,
    source_label: str = DATASET_SOURCES["huggingface_mirror"],
) -> dict[str, Any]:
    """Validate dataset schema, types, missing values, duplicates, and distributions.

    Returns a JSON-serializable summary dictionary. Raises DatasetValidationError
    if required columns are missing, empty, or contain invalid values.
    """
    if df is None or df.empty:
        raise DatasetValidationError("Dataset is empty (0 rows).")

    discrepancies: list[str] = []
    actual_columns = list(df.columns)
    missing_cols = [col for col in EXPECTED_COLUMNS if col not in actual_columns]
    if missing_cols:
        raise DatasetValidationError(
            f"Missing required columns: {missing_cols}. Found columns: {actual_columns}"
        )

    extra_cols = [col for col in actual_columns if col not in EXPECTED_COLUMNS]
    if extra_cols:
        discrepancies.append(f"Unexpected extra columns found: {extra_cols}")

    if actual_columns != EXPECTED_COLUMNS:
        discrepancies.append(
            f"Column order {actual_columns} differs from canonical order {EXPECTED_COLUMNS}."
        )

    missing_values = {col: int(df[col].isna().sum()) for col in EXPECTED_COLUMNS}
    total_missing = sum(missing_values.values())
    if total_missing > 0:
        raise DatasetValidationError(
            f"Dataset contains missing values: { {k: v for k, v in missing_values.items() if v > 0} }"
        )

    for feat in EXPECTED_FEATURES:
        if not pd.api.types.is_numeric_dtype(df[feat]):
            raise DatasetValidationError(
                f"Feature '{feat}' must be numeric, found dtype '{df[feat].dtype}'."
            )
        if np.isinf(df[feat].to_numpy(dtype=float)).any():
            raise DatasetValidationError(f"Feature '{feat}' contains infinite values.")

    if not (
        pd.api.types.is_string_dtype(df[TARGET_COLUMN])
        or pd.api.types.is_object_dtype(df[TARGET_COLUMN])
    ):
        discrepancies.append(
            f"Target column '{TARGET_COLUMN}' has dtype '{df[TARGET_COLUMN].dtype}' instead of string/object."
        )

    labels_series = df[TARGET_COLUMN].astype(str).str.strip()
    if (labels_series == "").any():
        raise DatasetValidationError("Target column contains empty string labels.")

    duplicate_rows = int(df[EXPECTED_COLUMNS].duplicated().sum())
    if duplicate_rows > 0:
        discrepancies.append(f"Found {duplicate_rows} exact duplicate row(s).")

    class_counts_raw = labels_series.value_counts().sort_index()
    class_distribution = {str(k): int(v) for k, v in class_counts_raw.items()}

    if len(df) != 2200:
        discrepancies.append(
            f"Row count is {len(df)} (commonly cited benchmark row count is 2,200)."
        )
    if len(class_distribution) != 22:
        discrepancies.append(
            f"Class count is {len(class_distribution)} (commonly cited benchmark class count is 22)."
        )

    feature_stats: dict[str, dict[str, float]] = {}
    iqr_outliers: dict[str, dict[str, Any]] = {}
    for feat in EXPECTED_FEATURES:
        col = df[feat].astype(float)
        feature_stats[feat] = {
            "min": round(float(col.min()), 4),
            "max": round(float(col.max()), 4),
            "mean": round(float(col.mean()), 4),
            "std": round(float(col.std(ddof=1)), 4),
            "median": round(float(col.median()), 4),
            "q05": round(float(col.quantile(0.05)), 4),
            "q25": round(float(col.quantile(0.25)), 4),
            "q75": round(float(col.quantile(0.75)), 4),
            "q95": round(float(col.quantile(0.95)), 4),
        }
        iqr_outliers[feat] = _compute_iqr_outliers(col)

    return {
        "source": source_label,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": actual_columns,
        "dtypes": {col: str(df[col].dtype) for col in EXPECTED_COLUMNS},
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "class_count": len(class_distribution),
        "class_names": sorted(class_distribution.keys()),
        "class_distribution": class_distribution,
        "feature_stats": feature_stats,
        "iqr_outliers": iqr_outliers,
        "discrepancies": discrepancies,
    }


def load_and_validate_dataset(
    path: Path = RAW_DATA_PATH,
    source_label: str = DATASET_SOURCES["huggingface_mirror"],
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load CSV from path, validate it, and return (clean_df, summary_dict)."""
    df = load_raw_dataset(path)
    summary = validate_dataset(df, source_label=source_label)
    clean_df = df[EXPECTED_COLUMNS].copy()
    clean_df[TARGET_COLUMN] = clean_df[TARGET_COLUMN].astype(str).str.strip()
    return clean_df, summary


def save_dataset_summary(
    summary: dict[str, Any],
    path: Path = PROCESSED_STATS_PATH,
) -> Path:
    """Persist validated dataset summary statistics to JSON."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return out_path
