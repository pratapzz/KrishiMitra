"""Central configuration, paths, and schema constants for KrishiMitra AI."""

from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
RAW_DATA_PATH: Path = RAW_DATA_DIR / "Crop_recommendation.csv"
PROCESSED_STATS_PATH: Path = PROCESSED_DATA_DIR / "dataset_summary.json"
DB_PATH: Path = DATA_DIR / "krishimitra.db"

MODELS_DIR: Path = PROJECT_ROOT / "models"
MODEL_PATH: Path = MODELS_DIR / "crop_recommendation_pipeline.joblib"
METADATA_PATH: Path = MODELS_DIR / "model_metadata.json"

REPORTS_DIR: Path = PROJECT_ROOT / "reports"
FIGURES_DIR: Path = REPORTS_DIR / "figures"
EVALUATION_REPORT_PATH: Path = REPORTS_DIR / "evaluation_report.md"
MODEL_COMPARISON_CSV_PATH: Path = REPORTS_DIR / "model_comparison.csv"
CLASSIFICATION_REPORT_CSV_PATH: Path = REPORTS_DIR / "classification_report.csv"

EXPECTED_FEATURES: list[str] = [
    "N",
    "P",
    "K",
    "temperature",
    "humidity",
    "ph",
    "rainfall",
]
TARGET_COLUMN: str = "label"
EXPECTED_COLUMNS: list[str] = [*EXPECTED_FEATURES, TARGET_COLUMN]

RANDOM_SEED: int = 42
TEST_SIZE: float = 0.2
CV_FOLDS: int = 5
MODEL_VERSION: str = "1.0.0"

DATASET_SOURCES: dict[str, str] = {
    "primary_kaggle": "https://www.kaggle.com/datasets/atharvaingle/crop-recommendation-dataset",
    "huggingface_mirror": "https://huggingface.co/datasets/Samarth-27/Crop-Recommendation-Parameters",
}

FEATURE_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "N": {
        "display_name": "Nitrogen (N)",
        "unit_note": "Soil nutrient measurement (unit unspecified in source)",
        "description": "Nitrogen content indicator in soil as recorded in the benchmark dataset.",
    },
    "P": {
        "display_name": "Phosphorus (P)",
        "unit_note": "Soil nutrient measurement (unit unspecified in source)",
        "description": "Phosphorus content indicator in soil as recorded in the benchmark dataset.",
    },
    "K": {
        "display_name": "Potassium (K)",
        "unit_note": "Soil nutrient measurement (unit unspecified in source)",
        "description": "Potassium content indicator in soil as recorded in the benchmark dataset.",
    },
    "temperature": {
        "display_name": "Temperature",
        "unit_note": "°C (Celsius)",
        "description": "Average environmental temperature associated with each crop sample.",
    },
    "humidity": {
        "display_name": "Relative Humidity",
        "unit_note": "% (Relative Humidity)",
        "description": "Relative atmospheric humidity associated with each crop sample.",
    },
    "ph": {
        "display_name": "Soil pH",
        "unit_note": "pH scale (0–14)",
        "description": "Soil acidity/alkalinity measurement.",
    },
    "rainfall": {
        "display_name": "Rainfall",
        "unit_note": "mm (millimeters)",
        "description": "Rainfall received associated with each crop sample.",
    },
}
