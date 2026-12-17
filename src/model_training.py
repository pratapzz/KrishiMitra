"""Reproducible ML training, cross-validation model selection, evaluation, and export."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from src.config import (
    CLASSIFICATION_REPORT_CSV_PATH,
    CV_FOLDS,
    DATASET_SOURCES,
    EVALUATION_REPORT_PATH,
    EXPECTED_FEATURES,
    FIGURES_DIR,
    METADATA_PATH,
    MODEL_COMPARISON_CSV_PATH,
    MODEL_PATH,
    MODEL_VERSION,
    PROCESSED_STATS_PATH,
    RANDOM_SEED,
    RAW_DATA_PATH,
    TEST_SIZE,
)
from src.data_loader import load_and_validate_dataset, save_dataset_summary
from src.preprocessing import split_features_target


def build_candidate_pipelines(random_seed: int = RANDOM_SEED) -> dict[str, Pipeline]:
    """Build leak-free sklearn Pipelines for all benchmark candidate estimators."""
    return {
        "DummyClassifier": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", DummyClassifier(strategy="most_frequent", random_state=random_seed)),
        ]),
        "DecisionTreeClassifier": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", DecisionTreeClassifier(random_state=random_seed)),
        ]),
        "RandomForestClassifier": Pipeline([
            ("scaler", StandardScaler()),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    random_state=random_seed,
                    n_jobs=-1,
                ),
            ),
        ]),
        "ExtraTreesClassifier": Pipeline([
            ("scaler", StandardScaler()),
            (
                "classifier",
                ExtraTreesClassifier(
                    n_estimators=200,
                    random_state=random_seed,
                    n_jobs=-1,
                ),
            ),
        ]),
    }


def _compute_train_feature_ranges(X_train: pd.DataFrame) -> dict[str, dict[str, float]]:
    """Compute min/max/quantiles strictly from training rows for OOD validation."""
    ranges: dict[str, dict[str, float]] = {}
    for col in EXPECTED_FEATURES:
        s = X_train[col].astype(float)
        ranges[col] = {
            "min": round(float(s.min()), 4),
            "max": round(float(s.max()), 4),
            "mean": round(float(s.mean()), 4),
            "std": round(float(s.std(ddof=1)), 4),
            "median": round(float(s.median()), 4),
            "q05": round(float(s.quantile(0.05)), 4),
            "q95": round(float(s.quantile(0.95)), 4),
        }
    return ranges


def _save_evaluation_figures(
    df: pd.DataFrame,
    comparison_df: pd.DataFrame,
    conf_matrix: np.ndarray,
    class_names: list[str],
    feature_importances: dict[str, float],
    figures_dir: Path,
) -> dict[str, str]:
    """Generate and save static evaluation and EDA figures for reports/."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    saved_paths: dict[str, str] = {}

    sns.set_theme(style="whitegrid")

    # 1. Model CV Comparison Chart
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    melted = comparison_df.melt(
        id_vars="model",
        value_vars=["cv_accuracy_mean", "cv_macro_f1_mean"],
        var_name="metric",
        value_name="score",
    )
    melted["metric"] = melted["metric"].map({
        "cv_accuracy_mean": "CV Accuracy",
        "cv_macro_f1_mean": "CV Macro F1",
    })
    sns.barplot(data=melted, x="model", y="score", hue="metric", ax=ax, palette=["#1B4332", "#52B788"])
    ax.set_ylim(0, 1.08)
    ax.set_title("Training Cross-Validation Model Comparison (5-Fold Stratified)")
    ax.set_xlabel("Candidate Estimator")
    ax.set_ylabel("Score")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    comp_path = figures_dir / "model_comparison.png"
    fig.savefig(comp_path, dpi=160)
    plt.close(fig)
    saved_paths["model_comparison"] = str(comp_path)

    # 2. Confusion Matrix Heatmap
    fig, ax = plt.subplots(figsize=(11.5, 9.5))
    sns.heatmap(
        conf_matrix,
        annot=True,
        fmt="d",
        cmap="Greens",
        xticklabels=class_names,
        yticklabels=class_names,
        cbar=True,
        ax=ax,
    )
    ax.set_title("Held-Out Test Set Confusion Matrix")
    ax.set_xlabel("Predicted Crop Label")
    ax.set_ylabel("True Crop Label")
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    plt.tight_layout()
    cm_path = figures_dir / "confusion_matrix.png"
    fig.savefig(cm_path, dpi=160)
    plt.close(fig)
    saved_paths["confusion_matrix"] = str(cm_path)

    # 3. Feature Importance Chart
    fi_series = pd.Series(feature_importances).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    fi_series.plot(kind="barh", color="#2D6A4F", ax=ax)
    ax.set_title("Selected Estimator Feature Importances (Gini Importance)")
    ax.set_xlabel("Relative Importance")
    ax.set_ylabel("Input Feature")
    plt.tight_layout()
    fi_path = figures_dir / "feature_importance.png"
    fig.savefig(fi_path, dpi=160)
    plt.close(fig)
    saved_paths["feature_importance"] = str(fi_path)

    # 4. Class Distribution Chart
    fig, ax = plt.subplots(figsize=(10, 4.5))
    counts = df["label"].value_counts().sort_index()
    counts.plot(kind="bar", color="#40916C", ax=ax)
    ax.set_title("Dataset Class Distribution (Samples per Crop)")
    ax.set_xlabel("Crop Label")
    ax.set_ylabel("Row Count")
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()
    dist_path = figures_dir / "class_distribution.png"
    fig.savefig(dist_path, dpi=160)
    plt.close(fig)
    saved_paths["class_distribution"] = str(dist_path)

    # 5. Feature Correlation Heatmap
    fig, ax = plt.subplots(figsize=(7.5, 6.0))
    corr = df[EXPECTED_FEATURES].corr()
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="YlGn", ax=ax)
    ax.set_title("Numeric Feature Correlation Matrix")
    plt.tight_layout()
    corr_path = figures_dir / "feature_correlation.png"
    fig.savefig(corr_path, dpi=160)
    plt.close(fig)
    saved_paths["feature_correlation"] = str(corr_path)

    return saved_paths


def _write_evaluation_markdown(
    metadata: dict[str, Any],
    comparison_df: pd.DataFrame,
    report_path: Path,
) -> None:
    """Write a transparent Markdown evaluation report summarizing CV and test metrics."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    test_m = metadata["test_metrics"]
    ds = metadata["dataset_summary"]

    lines = [
        "# KrishiMitra AI — Model Evaluation Report",
        "",
        f"- **Model Version:** `{metadata['model_version']}`",
        f"- **Training Timestamp (UTC):** `{metadata['training_date']}`",
        f"- **Dataset Source:** {metadata['dataset_source']}",
        f"- **Dataset Size:** {ds['row_count']} rows, {ds['class_count']} crop classes, {ds['duplicate_rows']} duplicate rows",
        f"- **Split Strategy:** Stratified train/test split (`test_size={metadata['test_size']}`, `random_state={metadata['random_seed']}`)",
        f"- **Model Selection Strategy:** {metadata['cv_folds']}-fold Stratified Cross-Validation on **training set only** (ranked by CV Macro F1)",
        "",
        "## Cross-Validation Model Comparison (Training Data Only)",
        "",
        "| Model | CV Accuracy (Mean ± Std) | CV Macro F1 (Mean ± Std) |",
        "| --- | --- | --- |",
    ]
    for _, row in comparison_df.iterrows():
        lines.append(
            f"| {row['model']} | {row['cv_accuracy_mean']:.4f} ± {row['cv_accuracy_std']:.4f} "
            f"| {row['cv_macro_f1_mean']:.4f} ± {row['cv_macro_f1_std']:.4f} |"
        )

    lines.extend([
        "",
        f"## Selected Estimator on Untouched Test Set: `{metadata['selected_model']}`",
        "",
        f"- **Test Accuracy:** {test_m['accuracy']:.4f} ({test_m['accuracy'] * 100:.2f}%)",
        f"- **Test Macro Precision:** {test_m['macro_precision']:.4f}",
        f"- **Test Macro Recall:** {test_m['macro_recall']:.4f}",
        f"- **Test Macro F1-Score:** {test_m['macro_f1']:.4f}",
        "",
        "## Feature Importances (Selected Estimator)",
        "",
        "| Feature | Gini Importance | Permutation Importance (Test Mean ± Std) |",
        "| --- | --- | --- |",
    ])
    perm = metadata["permutation_importances"]
    for feat, imp in sorted(metadata["feature_importances"].items(), key=lambda kv: kv[1], reverse=True):
        p_info = perm.get(feat, {"mean": 0.0, "std": 0.0})
        lines.append(
            f"| `{feat}` | {imp:.4f} | {p_info['mean']:.4f} ± {p_info['std']:.4f} |"
        )

    lines.extend([
        "",
        "## Methodological Limitations",
        "",
        "- **Benchmark Scope:** 2,200 rows across 22 classes with clean separation in benchmark space can produce very high random-holdout accuracy that does not automatically generalize to real-world regional soils or unrepresented microclimates.",
        "- **Missing Agronomic Variables:** Soil texture, organic carbon, salinity, irrigation access, pest history, sowing season, and local crop economics are absent.",
        "- **Decision-Support Only:** Output probabilities express statistical similarity to the benchmark dataset and must not replace local agronomist validation.",
        "",
    ])

    report_path.write_text("\n".join(lines), encoding="utf-8")


def run_training_pipeline(
    data_path: Path = RAW_DATA_PATH,
    model_path: Path = MODEL_PATH,
    metadata_path: Path = METADATA_PATH,
    stats_path: Path = PROCESSED_STATS_PATH,
    evaluation_report_path: Path = EVALUATION_REPORT_PATH,
    comparison_csv_path: Path = MODEL_COMPARISON_CSV_PATH,
    classification_csv_path: Path = CLASSIFICATION_REPORT_CSV_PATH,
    figures_dir: Path = FIGURES_DIR,
    random_seed: int = RANDOM_SEED,
    test_size: float = TEST_SIZE,
    cv_folds: int = CV_FOLDS,
    source_label: str = DATASET_SOURCES["huggingface_mirror"],
) -> dict[str, Any]:
    """Execute end-to-end validation, stratified split, CV selection, test evaluation, and export."""
    df, dataset_summary = load_and_validate_dataset(path=data_path, source_label=source_label)
    save_dataset_summary(dataset_summary, path=stats_path)

    X, y = split_features_target(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_seed,
        stratify=y,
    )

    train_feature_ranges = _compute_train_feature_ranges(X_train)

    cv = StratifiedKFold(n_splits=cv_folds, shuffle=True, random_state=random_seed)
    candidates = build_candidate_pipelines(random_seed=random_seed)

    cv_rows: list[dict[str, Any]] = []
    for name, pipeline in candidates.items():
        scores = cross_validate(
            pipeline,
            X_train,
            y_train,
            cv=cv,
            scoring={"accuracy": "accuracy", "macro_f1": "f1_macro"},
            n_jobs=-1,
        )
        cv_rows.append({
            "model": name,
            "cv_accuracy_mean": float(np.mean(scores["test_accuracy"])),
            "cv_accuracy_std": float(np.std(scores["test_accuracy"])),
            "cv_macro_f1_mean": float(np.mean(scores["test_macro_f1"])),
            "cv_macro_f1_std": float(np.std(scores["test_macro_f1"])),
        })

    comparison_df = pd.DataFrame(cv_rows).sort_values(
        by=["cv_macro_f1_mean", "cv_accuracy_mean"],
        ascending=False,
    ).reset_index(drop=True)

    selected_model_name = str(comparison_df.iloc[0]["model"])
    selected_pipeline = build_candidate_pipelines(random_seed=random_seed)[selected_model_name]
    selected_pipeline.fit(X_train, y_train)

    y_pred = selected_pipeline.predict(X_test)
    class_names = [str(c) for c in selected_pipeline.classes_]

    test_accuracy = float(accuracy_score(y_test, y_pred))
    test_macro_precision = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    test_macro_recall = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    test_macro_f1 = float(f1_score(y_test, y_pred, average="macro", zero_division=0))

    cls_report_dict = classification_report(
        y_test,
        y_pred,
        labels=class_names,
        output_dict=True,
        zero_division=0,
    )
    conf_matrix = confusion_matrix(y_test, y_pred, labels=class_names)

    estimator = selected_pipeline.named_steps["classifier"]
    if hasattr(estimator, "feature_importances_"):
        raw_importances = estimator.feature_importances_
        feature_importances = {
            feat: round(float(val), 6)
            for feat, val in zip(EXPECTED_FEATURES, raw_importances)
        }
    else:
        feature_importances = {feat: 0.0 for feat in EXPECTED_FEATURES}

    perm_result = permutation_importance(
        selected_pipeline,
        X_test,
        y_test,
        n_repeats=10,
        random_state=random_seed,
        n_jobs=-1,
    )
    permutation_importances = {
        feat: {
            "mean": round(float(perm_result.importances_mean[i]), 6),
            "std": round(float(perm_result.importances_std[i]), 6),
        }
        for i, feat in enumerate(EXPECTED_FEATURES)
    }

    saved_figures = _save_evaluation_figures(
        df=df,
        comparison_df=comparison_df,
        conf_matrix=conf_matrix,
        class_names=class_names,
        feature_importances=feature_importances,
        figures_dir=figures_dir,
    )

    comparison_csv_path.parent.mkdir(parents=True, exist_ok=True)
    comparison_df.to_csv(comparison_csv_path, index=False)

    cls_df = pd.DataFrame(cls_report_dict).transpose()
    cls_df.to_csv(classification_csv_path, index_label="class_or_avg")

    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(selected_pipeline, model_path)

    metadata: dict[str, Any] = {
        "model_version": MODEL_VERSION,
        "training_date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset_source": source_label,
        "random_seed": random_seed,
        "test_size": test_size,
        "train_row_count": int(len(X_train)),
        "test_row_count": int(len(X_test)),
        "cv_folds": cv_folds,
        "feature_names": EXPECTED_FEATURES,
        "class_names": class_names,
        "selected_model": selected_model_name,
        "supports_predict_proba": bool(hasattr(selected_pipeline, "predict_proba")),
        "train_feature_ranges": train_feature_ranges,
        "dataset_summary": dataset_summary,
        "cv_comparison": comparison_df.to_dict(orient="records"),
        "test_metrics": {
            "accuracy": round(test_accuracy, 6),
            "macro_precision": round(test_macro_precision, 6),
            "macro_recall": round(test_macro_recall, 6),
            "macro_f1": round(test_macro_f1, 6),
        },
        "classification_report": cls_report_dict,
        "confusion_matrix": conf_matrix.tolist(),
        "feature_importances": feature_importances,
        "permutation_importances": permutation_importances,
        "saved_figures": saved_figures,
    }

    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with metadata_path.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    _write_evaluation_markdown(metadata, comparison_df, evaluation_report_path)
    return metadata
