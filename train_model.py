"""CLI entry point to validate the dataset, train & compare ML models, and export artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import RAW_DATA_PATH
from src.model_training import run_training_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train and evaluate KrishiMitra AI crop recommendation models."
    )
    parser.add_argument(
        "--data-path",
        type=Path,
        default=RAW_DATA_PATH,
        help="Path to the raw Crop_recommendation.csv dataset.",
    )
    args = parser.parse_args()

    metadata = run_training_pipeline(data_path=args.data_path)
    ds = metadata["dataset_summary"]
    test_m = metadata["test_metrics"]

    print("=== KrishiMitra AI Training Complete ===")
    print(f"Dataset: {ds['row_count']} rows | {ds['class_count']} classes | {ds['duplicate_rows']} duplicates")
    if ds["discrepancies"]:
        print(f"Discrepancies noted: {ds['discrepancies']}")
    print("\n5-Fold Stratified CV Results (Training Data Only):")
    for row in metadata["cv_comparison"]:
        print(
            f"  - {row['model']:<24} | CV Acc: {row['cv_accuracy_mean']:.4f} ± {row['cv_accuracy_std']:.4f} "
            f"| CV Macro F1: {row['cv_macro_f1_mean']:.4f} ± {row['cv_macro_f1_std']:.4f}"
        )
    print(f"\nSelected Model: {metadata['selected_model']} (v{metadata['model_version']})")
    print(
        f"Untouched Test Set Metrics -> Accuracy: {test_m['accuracy']:.4f} | "
        f"Macro Precision: {test_m['macro_precision']:.4f} | "
        f"Macro Recall: {test_m['macro_recall']:.4f} | "
        f"Macro F1: {test_m['macro_f1']:.4f}"
    )


if __name__ == "__main__":
    main()
