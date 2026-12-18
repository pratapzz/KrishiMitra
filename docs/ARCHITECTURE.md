# KrishiMitra architecture

The primary application uses React in `frontend` and FastAPI in `backend`. The browser calls same-origin API routes. The server uses the crop pipeline, local language search, photo screening, weather services and SQLite. The Streamlit interface below is an optional analysis tool.

## Serving a farmer request

The [Android project](../mobile) bundles the same React build inside Capacitor. Its native bridge calls the HTTPS service and uses Android Credential Manager for Google identity. The server verifies the Google token and a single-use nonce before issuing a session. A verified email can access the same farm with the separate KrishiMitra password.

For a leaf photo, the client resizes the image before sending it to the service. The server checks image quality and compares two views using MobileNet. A classifier trained on field photographs can offer a tentative hint. If the outcome is unclear, the interface can request a second review when sharing is enabled and quota remains. A provider failure leaves the original guidance available.

See [operations](OPERATIONS.md) for storage options and external data dependencies.

## Overview
KrishiMitra AI is a modular Python machine learning application built for **Doomsnight 2026 (GDG On Campus NSEC)** under the problem statement **AI-Based Smart Crop Recommendation System (Tier 1)**.

The application separates data validation, preprocessing, training/evaluation, inference, visualization, crop reference metadata, report export, and the Streamlit UI into dedicated, testable modules.

## Directory Layout

```text
KrishiMitra/
├── app.py                              # Streamlit web application (6 navigation views + report downloads)
├── train_model.py                      # CLI entry point for dataset validation, CV selection & evaluation
├── requirements.txt                    # Python dependencies
├── pytest.ini                          # Pytest path configuration
├── .gitignore                          # Git exclusions (.venv, cache, secrets, temp files)
├── .streamlit/
│   └── config.toml                     # Agri-tech UI color palette & headless server settings
├── data/
│   ├── raw/
│   │   ├── Crop_recommendation.csv     # Verified 2,200-row, 22-crop benchmark CSV
│   │   └── DATASET_README.md           # Source dataset documentation
│   └── processed/
│       └── dataset_summary.json        # Validated dataset statistics & audit summary
├── models/
│   ├── crop_recommendation_pipeline.joblib  # Serialized scikit-learn Pipeline (scaler + classifier)
│   └── model_metadata.json             # Training config, CV comparison, test metrics, confusion matrix
├── reports/
│   ├── evaluation_report.md            # Generated Markdown model evaluation summary
│   ├── model_comparison.csv            # 5-fold CV comparison table
│   ├── classification_report.csv       # Per-class test metrics table
│   └── figures/                        # Saved Matplotlib/Seaborn charts
├── notebooks/
│   └── eda_and_modeling.ipynb          # Reproducible exploratory data analysis notebook
├── docs/
│   ├── ARCHITECTURE.md                 # System design and data-flow guide
│   └── MODEL_CARD.md                   # Model card, intended use, and limitations
├── src/
│   ├── config.py                       # Relative paths, feature schemas, constants
│   ├── i18n.py                         # Localization scaffolding (English default; bn/hi ready)
│   ├── data_loader.py                  # Schema, type, missing-value, duplicate & range checks
│   ├── preprocessing.py                # Physical-bounds validation & OOD detection (no silent clipping)
│   ├── model_training.py               # Stratified split, leak-free CV comparison & test evaluation
│   ├── predictor.py                    # Model loading & top-3 probability ranking
│   ├── crop_information.py             # Factual reference metadata for all 22 dataset crop labels
│   ├── visualizations.py               # Interactive Plotly figures for soil, climate & model insights
│   └── report_generator.py             # Downloadable PDF (fpdf2) & CSV prediction reports
└── tests/
    ├── test_data.py                    # Schema, missing/invalid values & crop catalog tests
    ├── test_model.py                   # Pipeline training, CV sanity & artifact loading tests
    ├── test_prediction.py              # Top-3 ordering, OOD warnings, validation & PDF/CSV tests
    └── test_app.py                     # Streamlit AppTest startup & full navigation tests
```

## End-to-End Data & ML Flow

1. **Data Validation (`src/data_loader.py`):**
   - Loads `data/raw/Crop_recommendation.csv`.
   - Verifies exact required columns (`N, P, K, temperature, humidity, ph, rainfall, label`), numeric feature types, absence of NaN/infinite values, duplicate count, and class counts.
2. **Leak-Free Training & Model Selection (`src/model_training.py`):**
   - Splits data into 80% training (1,760 rows) and 20% untouched test (440 rows) using `train_test_split(..., stratify=y, random_state=42)`.
   - Wraps `StandardScaler` + candidate classifier inside a `sklearn.pipeline.Pipeline` so scaling statistics are computed strictly inside each cross-validation fold on training data only.
   - Evaluates 4 estimators via 5-fold `StratifiedKFold` CV on `X_train`: `DummyClassifier`, `DecisionTreeClassifier`, `RandomForestClassifier`, and `ExtraTreesClassifier`.
   - Selects the top estimator by CV Macro F1, fits it on full `X_train`, and evaluates once on untouched `X_test`.
3. **Validated Inference (`src/preprocessing.py` & `src/predictor.py`):**
   - Rejects non-numeric, NaN/Inf, or physically impossible values (e.g., negative nutrients/rainfall, pH outside `[0, 14]`, humidity outside `[0, 100]`).
   - Flags out-of-distribution values outside verified training `[min, max]` ranges with explicit user warnings **without** silent clipping.
   - Returns top-3 predicted crops ordered by `predict_proba` probability.
4. **Offline-Capable UI & Reporting (`app.py`, `src/visualizations.py`, `src/report_generator.py`):**
   - Runs completely offline once dependencies and data/model files are present.
   - Generates downloadable CSV and PDF reports with timestamps, entered values, top-3 matches, model version, and experimental disclaimers.
