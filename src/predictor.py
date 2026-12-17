"""Model loading and validated top-3 prediction service for KrishiMitra AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import joblib

from src.config import METADATA_PATH, MODEL_PATH
from src.preprocessing import build_feature_dataframe, validate_user_inputs


class ModelArtifactsMissingError(FileNotFoundError):
    """Raised when saved model pipeline or metadata artifacts are missing."""


def load_model_artifacts(
    model_path: Path = MODEL_PATH,
    metadata_path: Path = METADATA_PATH,
) -> tuple[Any, dict[str, Any]]:
    """Load the serialized scikit-learn pipeline and its evaluation metadata."""
    m_path = Path(model_path)
    meta_path = Path(metadata_path)
    if not m_path.exists() or not meta_path.exists():
        raise ModelArtifactsMissingError(
            f"Model artifacts not found (expected `{m_path}` and `{meta_path}`). "
            "Run `python train_model.py` first to validate the dataset and train the model."
        )

    pipeline = joblib.load(m_path)
    with meta_path.open("r", encoding="utf-8") as f:
        metadata = json.load(f)
    return pipeline, metadata


def predict_crop(
    inputs: Mapping[str, Any],
    pipeline: Any,
    metadata: Mapping[str, Any],
    top_k: int = 3,
    lang: str = "en",
) -> dict[str, Any]:
    """Validate user inputs and compute top-k crop predictions from the trained pipeline."""
    validation = validate_user_inputs(
        inputs,
        training_feature_ranges=metadata.get("train_feature_ranges"),
        lang=lang,
    )
    if not validation.is_valid:
        raise ValueError("; ".join(validation.errors))

    X_input = build_feature_dataframe(validation.cleaned_features)
    predicted_crop = str(pipeline.predict(X_input)[0])

    top_predictions: list[dict[str, Any]] = []
    supports_probabilities = hasattr(pipeline, "predict_proba")

    if supports_probabilities:
        probs = pipeline.predict_proba(X_input)[0]
        classes = [str(c) for c in pipeline.classes_]
        ranked = sorted(
            zip(classes, probs),
            key=lambda item: float(item[1]),
            reverse=True,
        )[:top_k]
        top_predictions = [
            {"crop": crop, "probability": round(float(prob), 6)}
            for crop, prob in ranked
        ]
        # Align top-1 label with highest probability if ties occur cleanly
        if top_predictions:
            predicted_crop = top_predictions[0]["crop"]
    else:
        top_predictions = [{"crop": predicted_crop, "probability": None}]

    return {
        "predicted_crop": predicted_crop,
        "top_predictions": top_predictions,
        "supports_probabilities": supports_probabilities,
        "warnings": validation.warnings,
        "warning_details": validation.warning_details,
        "cleaned_features": validation.cleaned_features,
        "model_version": metadata.get("model_version", "unknown"),
        "selected_model": metadata.get("selected_model", "unknown"),
        "training_date": metadata.get("training_date", "unknown"),
        "test_metrics": metadata.get("test_metrics", {}),
    }
