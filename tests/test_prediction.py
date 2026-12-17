"""Tests for input validation, top-3 crop predictions, and PDF/CSV report generation."""

from __future__ import annotations

import math

import pytest

from src.config import METADATA_PATH, MODEL_PATH
from src.predictor import load_model_artifacts, predict_crop
from src.preprocessing import validate_user_inputs
from src.report_generator import generate_csv_report, generate_pdf_report


def test_valid_prediction_and_top_three_ordering() -> None:
    """Verify prediction returns top-3 descending probabilities and matches top-1."""
    pipeline, metadata = load_model_artifacts(MODEL_PATH, METADATA_PATH)
    sample = {
        "N": 90.0,
        "P": 42.0,
        "K": 43.0,
        "temperature": 20.9,
        "humidity": 82.0,
        "ph": 6.5,
        "rainfall": 202.9,
    }
    res = predict_crop(sample, pipeline, metadata, top_k=3)
    top3 = res["top_predictions"]
    assert len(top3) == 3
    assert res["predicted_crop"] == top3[0]["crop"]
    probs = [item["probability"] for item in top3]
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert probs == sorted(probs, reverse=True)
    assert res["warnings"] == []


def test_out_of_distribution_warning_without_clipping() -> None:
    """Out-of-distribution values must trigger warnings and never be silently clipped."""
    pipeline, metadata = load_model_artifacts(MODEL_PATH, METADATA_PATH)
    ood_sample = {
        "N": 250.0,
        "P": 42.0,
        "K": 43.0,
        "temperature": 22.0,
        "humidity": 80.0,
        "ph": 6.5,
        "rainfall": 200.0,
    }
    res = predict_crop(ood_sample, pipeline, metadata, top_k=3)
    assert res["cleaned_features"]["N"] == 250.0
    assert any("Out-of-distribution" in w and "Nitrogen (N)" in w for w in res["warnings"])


@pytest.mark.parametrize(
    "bad_patch",
    [
        {"N": -5.0},
        {"humidity": 120.0},
        {"ph": 15.0},
        {"rainfall": -10.0},
        {"temperature": math.nan},
        {"P": "abc"},
        {"K": True},
    ],
)
def test_invalid_inputs_rejected(bad_patch: dict) -> None:
    """Invalid, non-finite, or physically impossible inputs must fail validation."""
    base = {
        "N": 50.0,
        "P": 40.0,
        "K": 40.0,
        "temperature": 25.0,
        "humidity": 70.0,
        "ph": 6.5,
        "rainfall": 120.0,
    }
    base.update(bad_patch)
    val = validate_user_inputs(base)
    assert not val.is_valid
    assert len(val.errors) >= 1


def test_csv_and_pdf_report_generation() -> None:
    """Verify downloadable CSV and PDF reports are non-empty and contain expected headers."""
    pipeline, metadata = load_model_artifacts(MODEL_PATH, METADATA_PATH)
    sample = {
        "N": 50.0,
        "P": 40.0,
        "K": 40.0,
        "temperature": 25.0,
        "humidity": 70.0,
        "ph": 6.5,
        "rainfall": 120.0,
    }
    res = predict_crop(sample, pipeline, metadata, top_k=3)
    model_info = {
        "selected_model": res["selected_model"],
        "model_version": res["model_version"],
        "training_date": res["training_date"],
        "test_accuracy": res["test_metrics"]["accuracy"],
        "test_macro_f1": res["test_metrics"]["macro_f1"],
    }

    csv_bytes = generate_csv_report(sample, res["top_predictions"], model_info)
    assert b"KrishiMitra AI" in csv_bytes
    assert b"EXPERIMENTAL USE DISCLAIMER" in csv_bytes

    pdf_bytes = generate_pdf_report(
        sample,
        res["top_predictions"],
        model_info,
        warnings=[
            "Out-of-distribution input for Nitrogen (N): entered 220.00, while training data spans [0.00, 140.00].",
            "Out-of-distribution input for Temperature: entered 48.00, while training data spans [8.83, 43.68].",
        ],
    )
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000
