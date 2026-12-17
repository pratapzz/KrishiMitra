"""Tests for dataset loading, schema validation, and crop metadata alignment."""

from __future__ import annotations

import pandas as pd
import pytest

from src.config import EXPECTED_COLUMNS, RAW_DATA_PATH
from src.crop_information import CROP_INFORMATION, get_crop_info
from src.data_loader import DatasetValidationError, load_and_validate_dataset, validate_dataset


def test_real_dataset_exists_and_validates() -> None:
    """Verify the real downloaded dataset passes full schema and quality checks."""
    df, summary = load_and_validate_dataset(RAW_DATA_PATH)
    assert list(df.columns) == EXPECTED_COLUMNS
    assert summary["row_count"] == 2200
    assert summary["class_count"] == 22
    assert sum(summary["missing_values"].values()) == 0
    assert summary["duplicate_rows"] == 0


def test_all_dataset_crops_have_catalog_metadata() -> None:
    """Verify every crop label in the actual CSV has factual metadata."""
    df, _ = load_and_validate_dataset(RAW_DATA_PATH)
    actual_labels = set(df["label"].unique())
    assert actual_labels == set(CROP_INFORMATION.keys())
    for label in actual_labels:
        info = get_crop_info(label)
        assert info["display_name"]
        assert info["description"]


def test_missing_columns_raises_validation_error() -> None:
    """Dataset missing required columns must raise DatasetValidationError."""
    bad_df = pd.DataFrame({"N": [10], "P": [20]})
    with pytest.raises(DatasetValidationError, match="Missing required columns"):
        validate_dataset(bad_df)


def test_missing_values_raises_validation_error() -> None:
    """Dataset with NaN values must raise DatasetValidationError."""
    df = pd.DataFrame(
        {
            "N": [90, None],
            "P": [42, 40],
            "K": [43, 41],
            "temperature": [21.0, 22.0],
            "humidity": [80.0, 81.0],
            "ph": [6.5, 6.4],
            "rainfall": [200.0, 210.0],
            "label": ["rice", "rice"],
        }
    )
    with pytest.raises(DatasetValidationError, match="missing values"):
        validate_dataset(df)


def test_non_numeric_feature_raises_validation_error() -> None:
    """Non-numeric feature values must fail validation."""
    df = pd.DataFrame(
        {
            "N": ["high"],
            "P": [42],
            "K": [43],
            "temperature": [21.0],
            "humidity": [80.0],
            "ph": [6.5],
            "rainfall": [200.0],
            "label": ["rice"],
        }
    )
    with pytest.raises(DatasetValidationError, match="must be numeric"):
        validate_dataset(df)
