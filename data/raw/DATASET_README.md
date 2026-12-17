# 🌱 Crop Recommendation Dataset

A machine learning dataset for **crop recommendation based on soil properties and environmental conditions**. The dataset contains measurements of essential soil nutrients and climatic parameters, along with the crop label that is suitable for those conditions.

This dataset can be used for **machine learning classification, agricultural analytics, decision-support systems, and smart farming applications**.

---

## 📌 Dataset Overview

| Property               | Details                                                      |
| ---------------------- | ------------------------------------------------------------ |
| **Dataset Name**       | Crop Recommendation Dataset                                  |
| **Task**               | Multi-class Classification                                   |
| **Domain**             | Agriculture / Machine Learning                               |
| **Primary Objective**  | Recommend the most suitable crop                             |
| **Input Features**     | Soil nutrients + environmental conditions                    |
| **Target Variable**    | Crop label                                                   |
| **Data Type**          | Tabular                                                      |
| **File Format**        | CSV                                                          |
| **ML Problem**         | Supervised Learning                                          |
| **Recommended Models** | Random Forest, XGBoost, SVM, Neural Networks, Decision Trees |

---

## 🎯 Purpose

The purpose of this dataset is to develop machine learning models capable of recommending an appropriate crop based on the characteristics of a particular agricultural environment.

The model learns relationships between:

* Nitrogen concentration
* Phosphorus concentration
* Potassium concentration
* Temperature
* Relative humidity
* Soil pH
* Rainfall

and the corresponding crop that is suitable for those conditions.

A trained model can then predict a crop recommendation for a new set of soil and environmental measurements.

---

## 📊 Dataset Features

The dataset contains the following variables:

| Feature       | Description                       | Unit / Representation     |
| ------------- | --------------------------------- | ------------------------- |
| `N`           | Nitrogen content in the soil      | Soil nutrient measurement |
| `P`           | Phosphorus content in the soil    | Soil nutrient measurement |
| `K`           | Potassium content in the soil     | Soil nutrient measurement |
| `temperature` | Average environmental temperature | °C                        |
| `humidity`    | Relative humidity                 | %                         |
| `ph`          | Soil acidity/alkalinity           | pH scale                  |
| `rainfall`    | Rainfall received                 | mm                        |
| `label`       | Recommended crop                  | Categorical               |

### Feature Types

**Numerical features**

```text
N
P
K
temperature
humidity
ph
rainfall
```

**Categorical target**

```text
label
```

---

## 🧠 Machine Learning Task

This dataset is primarily designed for a **multi-class classification problem**.

Given:

```text
N
P
K
temperature
humidity
ph
rainfall
```

the machine learning model predicts:

```text
label
```

### Example

Input:

```text
N = 90
P = 42
K = 43
temperature = 20.8
humidity = 82.0
ph = 6.5
rainfall = 202.9
```

Possible prediction:

```text
Recommended Crop: Rice
```

> The example above illustrates the prediction format. The actual prediction depends on the trained model and dataset.

---

## 🔬 Potential Applications

This dataset can be used for:

* 🌾 Crop recommendation systems
* 🤖 Machine learning classification
* 🌱 Smart agriculture
* 🚜 Precision farming
* 📈 Agricultural data analysis
* 🌦️ Climate-aware crop selection
* 🧑‍🌾 Decision-support systems
* 📱 Agricultural recommendation applications
* 🔬 Machine learning experimentation
* 🎓 Academic and educational projects

---

## 🏗️ Suggested Machine Learning Pipeline

A typical machine learning workflow using this dataset is:

```text
Raw Dataset
     │
     ▼
Data Loading
     │
     ▼
Data Cleaning
     │
     ▼
Exploratory Data Analysis
     │
     ▼
Feature / Target Separation
     │
     ▼
Train / Test Split
     │
     ▼
Feature Scaling (if required)
     │
     ▼
Model Training
     │
     ▼
Model Evaluation
     │
     ▼
Crop Prediction
```

---

## 🤖 Recommended Algorithms

Several supervised learning algorithms can be evaluated on this dataset.

### Baseline Models

* Logistic Regression
* Decision Tree
* K-Nearest Neighbors

### Ensemble Models

* Random Forest
* Gradient Boosting
* XGBoost
* LightGBM

### Other Models

* Support Vector Machine
* Neural Networks
* Multilayer Perceptron

For a practical crop recommendation system, **Random Forest and gradient-boosting models** are strong candidates because they can capture nonlinear relationships between environmental conditions and crop classes.

---

## 📈 Evaluation Metrics

Because the task is multi-class classification, recommended evaluation metrics include:

* Accuracy
* Precision
* Recall
* F1-score
* Confusion Matrix

For a more complete evaluation, macro-averaged and weighted F1-scores can also be reported.

Example:

```text
Accuracy
Precision
Recall
F1-Score
Confusion Matrix
```

---

## 🔎 Data Exploration

Useful exploratory analyses include:

* Distribution of nitrogen levels
* Distribution of phosphorus levels
* Distribution of potassium levels
* Temperature distribution
* Humidity distribution
* Soil pH distribution
* Rainfall distribution
* Crop-class distribution
* Feature correlations
* Feature distributions by crop
* Outlier analysis

Example visualizations:

```text
Feature Distribution
        ↓
Correlation Analysis
        ↓
Crop-wise Comparison
        ↓
Feature Importance
```

---

## 🧹 Data Preprocessing

Depending on the version of the dataset, preprocessing may include:

1. Checking for missing values
2. Checking for duplicate records
3. Detecting anomalous values
4. Validating feature ranges
5. Separating input features and target labels
6. Encoding categorical labels if required
7. Splitting data into training and testing sets
8. Scaling numerical features when required by the selected algorithm

Tree-based models generally do not require feature scaling, while algorithms such as SVM, KNN, and neural networks may benefit from scaling.

---

## ⚠️ Dataset Limitations

This dataset should be considered a **machine learning research and educational dataset**, not a standalone agricultural decision-making system.

Crop suitability can depend on many factors that may not be represented in the dataset, including:

* Soil type
* Geographic location
* Season
* Crop variety
* Irrigation availability
* Local weather patterns
* Pest and disease conditions
* Soil depth
* Soil organic matter
* Agricultural practices
* Market conditions
* Extreme weather events

Therefore, predictions generated from a model trained on this dataset should **not be treated as professional agricultural advice** without additional validation and domain expertise.

---

## 🌍 Responsible Use

Users should avoid treating model predictions as guaranteed crop recommendations.

A responsible production system should combine machine learning predictions with:

* Local agricultural knowledge
* Regional climate data
* Current weather information
* Soil testing
* Expert agricultural recommendations
* Historical crop performance
* Real-world validation

The model should be viewed as a **decision-support tool**, rather than a replacement for agricultural expertise.

---

## 🧪 Example Python Usage

```python
import pandas as pd

# Load dataset
df = pd.read_csv("Crop_recommendation.csv")

# Inspect dataset
print(df.head())
print(df.info())

# Separate features and target
X = df.drop("label", axis=1)
y = df["label"]

print("Features:")
print(X.columns)

print("\nTarget classes:")
print(y.unique())
```

---

## 🌳 Example Model

A Random Forest classifier can be used as a baseline:

```python
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print(classification_report(y_test, predictions))
```

---

## 🚀 From Dataset to Production Application

This dataset can serve as the foundation for a complete crop recommendation application:

```text
                    ┌─────────────────────┐
                    │   Soil / Weather    │
                    │       Inputs        │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Data Validation   │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   ML Classification │
                    │        Model        │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Crop Recommendation │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Web / Mobile App  │
                    └─────────────────────┘
```

A production implementation could additionally integrate:

* REST API
* Flask / FastAPI backend
* React frontend
* Database storage
* Weather APIs
* Soil data
* Model monitoring
* Cloud deployment

---

## 📁 Dataset Structure

Recommended repository structure:

```text
crop-recommendation-dataset/
│
├── Crop_recommendation.csv
├── README.md
└── LICENSE
```

---

## 📋 Data Schema

```text
N              → Numerical
P              → Numerical
K              → Numerical
temperature   → Numerical
humidity      → Numerical
ph            → Numerical
rainfall      → Numerical
label         → Categorical
```

---

## 🔐 Data Quality Considerations

Before using the dataset for research or production, users should verify:

* Missing values
* Duplicate records
* Class balance
* Feature distributions
* Physically plausible values
* Measurement units
* Data provenance
* Label consistency

Additional validation is recommended before deploying a model trained on this dataset in a real agricultural environment.

---

## 📜 License

Please refer to the repository's license file for the applicable terms of use.

If the original dataset was obtained from another source, users should also review and comply with the **original dataset's license and attribution requirements**.

---

## 🙌 Intended Audience

This dataset is suitable for:

* Students
* Machine learning practitioners
* Data scientists
* AI/ML researchers
* Agricultural technology developers
* Academic projects
* Smart farming researchers
* Developers building crop recommendation prototypes

---

## ⭐ Citation

If you use this dataset in a project, research work, publication, or application, please provide appropriate attribution to the original dataset source and follow its licensing requirements.


---

## 📌 Disclaimer

This dataset is provided for **research, educational, and machine learning development purposes**.

Predictions generated from models trained on this dataset may not accurately represent real-world agricultural conditions. Users should validate predictions against local soil, climate, crop, and agricultural information before making real-world decisions.

## Indian district history
india_history.json aggregates [Crop Production in India](https://www.kaggle.com/datasets/abhinand05/crop-production-in-india).
For each state, district and overlapping crop, count distinct crop years where both area and production were positive. Older district names may differ. Missing coverage is unknown. The history provides local context only. It has no matched NPK measurements and cannot be used as extra soil training rows.
