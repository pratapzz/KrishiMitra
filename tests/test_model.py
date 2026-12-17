"""Tests for reproducible training pipeline, CV comparison, and artifact loading."""

from __future__ import annotations

from pathlib import Path

from src.config import METADATA_PATH, MODEL_PATH, RAW_DATA_PATH
from src.model_training import run_training_pipeline
from src.predictor import ModelArtifactsMissingError, load_model_artifacts


def test_saved_model_artifacts_load_and_have_valid_metadata() -> None:
    """Verify the saved model pipeline and metadata load cleanly."""
    pipeline, metadata = load_model_artifacts(MODEL_PATH, METADATA_PATH)
    assert hasattr(pipeline, "predict")
    assert hasattr(pipeline, "predict_proba")
    assert metadata["selected_model"] in {
        "RandomForestClassifier",
        "ExtraTreesClassifier",
        "DecisionTreeClassifier",
        "DummyClassifier",
    }
    assert len(metadata["class_names"]) == 22
    assert len(metadata["cv_comparison"]) == 4
    assert 0.0 <= metadata["test_metrics"]["accuracy"] <= 1.0
    assert 0.0 <= metadata["test_metrics"]["macro_f1"] <= 1.0


def test_training_pipeline_end_to_end_in_temp_dir(tmp_path: Path) -> None:
    """Execute the full training pipeline into a temporary directory and check outputs."""
    model_file = tmp_path / "model.joblib"
    meta_file = tmp_path / "meta.json"
    stats_file = tmp_path / "stats.json"
    eval_md = tmp_path / "eval.md"
    comp_csv = tmp_path / "comp.csv"
    cls_csv = tmp_path / "cls.csv"
    figs_dir = tmp_path / "figs"

    metadata = run_training_pipeline(
        data_path=RAW_DATA_PATH,
        model_path=model_file,
        metadata_path=meta_file,
        stats_path=stats_file,
        evaluation_report_path=eval_md,
        comparison_csv_path=comp_csv,
        classification_csv_path=cls_csv,
        figures_dir=figs_dir,
    )

    assert model_file.exists()
    assert meta_file.exists()
    assert eval_md.exists()
    assert comp_csv.exists()
    assert cls_csv.exists()
    assert (figs_dir / "confusion_matrix.png").exists()

    # Ensure selected ensemble substantially outperforms DummyClassifier CV baseline
    cv_by_model = {row["model"]: row for row in metadata["cv_comparison"]}
    assert cv_by_model["DummyClassifier"]["cv_accuracy_mean"] < 0.1
    assert cv_by_model[metadata["selected_model"]]["cv_macro_f1_mean"] > 0.9


def test_missing_model_artifacts_raises_friendly_error(tmp_path: Path) -> None:
    """Loading nonexistent artifacts must raise ModelArtifactsMissingError."""
    import pytest

    with pytest.raises(ModelArtifactsMissingError):
        load_model_artifacts(tmp_path / "missing.joblib", tmp_path / "missing.json")
