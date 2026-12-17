"""Tests for Personalized Crop Advisor combining ML predictions and farm context."""

from __future__ import annotations

from src.config import METADATA_PATH, MODEL_PATH, RAW_DATA_PATH
from src.data_loader import load_and_validate_dataset
from src.personalized_advisor import build_personalized_advice
from src.predictor import load_model_artifacts


def test_personalized_advisor_separates_ml_from_farm_context() -> None:
    """Verify ML predictions combine transparently with farm-context risk/support checks."""
    df, _ = load_and_validate_dataset(RAW_DATA_PATH)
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
    farm_profile = {
        "land_area": 2.0,
        "land_unit": "bigha",
        "soil_type": "Unknown / Not Tested",
        "irrigation_availability": "Rainfed Only",
        "budget_inr": 0.0,
        "previous_crop": "rice",
        "current_season": "Kharif (Monsoon)",
    }

    advice = build_personalized_advice(
        sample,
        pipeline,
        metadata,
        df,
        farm_profile=farm_profile,
        top_k=3,
    )
    assert advice["ml_result"]["predicted_crop"] == "rice"
    assert len(advice["ml_result"]["top_predictions"]) == 3
    assert "ONLY evaluates 7 numerical inputs" in advice["ml_model_scope_note"]
    assert any("Water risk" in msg for msg in advice["unsuitable_or_risks"])
    assert any("rotation" in msg.lower() for msg in advice["unsuitable_or_risks"])
    assert any("budget" in msg.lower() for msg in advice["missing_information"])
    assert len(advice["verify_before_sowing"]) >= 3


def test_personalized_advisor_without_profile_flags_missing_context() -> None:
    """Without a saved farm profile, missing_information must explicitly note it."""
    df, _ = load_and_validate_dataset(RAW_DATA_PATH)
    pipeline, metadata = load_model_artifacts(MODEL_PATH, METADATA_PATH)
    sample = {
        "N": 40.0,
        "P": 60.0,
        "K": 80.0,
        "temperature": 18.0,
        "humidity": 18.0,
        "ph": 7.0,
        "rainfall": 75.0,
    }
    advice = build_personalized_advice(sample, pipeline, metadata, df, farm_profile=None)
    assert any("No My Farm" in msg for msg in advice["missing_information"])
