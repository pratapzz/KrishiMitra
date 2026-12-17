# KrishiMitra AI — Model Evaluation Report

- **Model Version:** `1.0.0`
- **Training Timestamp (UTC):** `2026-12-16T18:03:35Z`
- **Dataset Source:** https://huggingface.co/datasets/Samarth-27/Crop-Recommendation-Parameters
- **Dataset Size:** 2200 rows, 22 crop classes, 0 duplicate rows
- **Split Strategy:** Stratified train/test split (`test_size=0.2`, `random_state=42`)
- **Model Selection Strategy:** 5-fold Stratified Cross-Validation on **training set only** (ranked by CV Macro F1)

## Cross-Validation Model Comparison (Training Data Only)

| Model | CV Accuracy (Mean ± Std) | CV Macro F1 (Mean ± Std) |
| --- | --- | --- |
| RandomForestClassifier | 0.9938 ± 0.0045 | 0.9937 ± 0.0046 |
| ExtraTreesClassifier | 0.9926 ± 0.0039 | 0.9926 ± 0.0039 |
| DecisionTreeClassifier | 0.9852 ± 0.0068 | 0.9852 ± 0.0068 |
| DummyClassifier | 0.0455 ± 0.0000 | 0.0040 ± 0.0000 |

## Selected Estimator on Untouched Test Set: `RandomForestClassifier`

- **Test Accuracy:** 0.9955 (99.55%)
- **Test Macro Precision:** 0.9957
- **Test Macro Recall:** 0.9955
- **Test Macro F1-Score:** 0.9955

## Feature Importances (Selected Estimator)

| Feature | Gini Importance | Permutation Importance (Test Mean ± Std) |
| --- | --- | --- |
| `rainfall` | 0.2196 | 0.1757 ± 0.0089 |
| `humidity` | 0.2171 | 0.3268 ± 0.0187 |
| `K` | 0.1808 | 0.1686 ± 0.0095 |
| `P` | 0.1513 | 0.1132 ± 0.0138 |
| `N` | 0.1034 | 0.2284 ± 0.0215 |
| `temperature` | 0.0755 | 0.0064 ± 0.0036 |
| `ph` | 0.0523 | 0.0105 ± 0.0046 |

## Methodological Limitations

- **Benchmark Scope:** 2,200 rows across 22 classes with clean separation in benchmark space can produce very high random-holdout accuracy that does not automatically generalize to real-world regional soils or unrepresented microclimates.
- **Missing Agronomic Variables:** Soil texture, organic carbon, salinity, irrigation access, pest history, sowing season, and local crop economics are absent.
- **Decision-Support Only:** Output probabilities express statistical similarity to the benchmark dataset and must not replace local agronomist validation.
