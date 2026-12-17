# Model Card — KrishiMitra AI Crop Pattern Classifier (v1.0.0)

## Model Details
- **Project:** KrishiMitra AI (Doomsnight 2026 — GDG On Campus NSEC)
- **Model Version:** `1.0.0`
- **Training Timestamp (UTC):** `2026-12-16T13:25:11Z`
- **Selected Estimator:** `RandomForestClassifier` (`n_estimators=200`, `random_state=42`) inside a scikit-learn `Pipeline` with `StandardScaler`
- **Input Features (7):** `N`, `P`, `K`, `temperature`, `humidity`, `ph`, `rainfall`
- **Target Classes (22):** `apple`, `banana`, `blackgram`, `chickpea`, `coconut`, `coffee`, `cotton`, `grapes`, `jute`, `kidneybeans`, `lentil`, `maize`, `mango`, `mothbeans`, `mungbean`, `muskmelon`, `orange`, `papaya`, `pigeonpeas`, `pomegranate`, `rice`, `watermelon`

## Dataset Source & Audit
- **Primary Benchmark Reference:** Kaggle `atharvaingle/crop-recommendation-dataset`
- **Verified Download Mirror:** Hugging Face `Samarth-27/Crop-Recommendation-Parameters` (`Crop_recommendation.csv`)
- **Verified Size:** 2,200 rows × 8 columns (100 rows per crop across 22 balanced classes)
- **Data Quality Check:** 0 missing values, 0 infinite values, 0 exact duplicate rows

## Training & Evaluation Methodology
- **Train/Test Split:** Stratified 80% train (1,760 rows) / 20% untouched test (440 rows), `random_state=42`
- **Cross-Validation (Training Split Only):** 5-fold Stratified CV (`shuffle=True`, `random_state=42`)

| Candidate Model | CV Accuracy (Mean ± Std) | CV Macro F1 (Mean ± Std) |
| --- | --- | --- |
| `RandomForestClassifier` | 0.9938 ± 0.0045 | 0.9937 ± 0.0046 |
| `ExtraTreesClassifier` | 0.9915 ± 0.0036 | 0.9914 ± 0.0036 |
| `DecisionTreeClassifier` | 0.9852 ± 0.0068 | 0.9852 ± 0.0068 |
| `DummyClassifier` (most_frequent) | 0.0455 ± 0.0000 | 0.0040 ± 0.0000 |

### Untouched Held-Out Test Set Metrics (`RandomForestClassifier`)
- **Accuracy:** `0.9955` (99.55%)
- **Macro Precision:** `0.9957`
- **Macro Recall:** `0.9955`
- **Macro F1-Score:** `0.9955`

## Intended Use & Out-of-Scope Uses
- **Intended Use:** Educational and hackathon decision-support prototype demonstrating tabular multi-class classification on soil and climate features.
- **Out-of-Scope Uses:** Real-world farm advisory without local agronomist verification; forecasting crop yield, profitability, market demand, pest risk, or irrigation schedules.

## Key Limitations & Ethical Considerations
1. **High Benchmark Accuracy Caveat:** The benchmark dataset exhibits well-separated numeric clusters per class, so random 80/20 holdout accuracy (99.55%) overstates expected accuracy on noisy real-world farm measurements.
2. **Missing Agronomic Context:** Soil texture, organic carbon, salinity, drainage, sowing season (Kharif/Rabi/Zaid), seed variety, and regional market conditions are absent.
3. **Nutrient Unit Ambiguity:** The dataset documentation records `N`, `P`, and `K` as soil nutrient measurements without lab unit standardization (e.g., kg/ha vs. ppm), so regional soil health card readings may differ in scale.
4. **Probability Interpretation:** `predict_proba` outputs reflect tree vote proportions relative to the 2,200 training patterns, not agronomic guarantees of success.
