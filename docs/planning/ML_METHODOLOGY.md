# ML METHODOLOGY

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0  

---

## 1. Problem Formulation

### 1.1 Regression Task

Given a time-series of traffic features observed at lane `l` up to time `t`, predict the congestion score at `t + h`:

```
f(X_{t-k:t}, l) → ŷ_{t+h}
```

Where:
- `X_{t-k:t}` = feature window (past k observations)
- `l` = lane/direction
- `h ∈ {5, 10, 15}` minutes (three separate prediction heads)
- `ŷ_{t+h}` = predicted congestion score [0, 100]

### 1.2 Classification Task (optional)

Map the score to a congestion level:

| Score Range | Level |
|-------------|-------|
| 0–25 | LOW |
| 26–50 | MODERATE |
| 51–75 | HIGH |
| 76–100 | SEVERE |

---

## 2. Input Features

| Feature | Type | Source | Notes |
|---------|------|---------|-------|
| hour | int | timestamp | 0–23 |
| day_of_week | int | timestamp | 0–6 |
| minute_of_day | int | timestamp | 0–1439 |
| vehicle_count | float | extractor | per window |
| car_count | float | extractor | |
| motorcycle_count | float | extractor | |
| bus_count | float | extractor | |
| truck_count | float | extractor | |
| average_speed | float | extractor | km/h |
| stopped_vehicle_count | float | extractor | |
| queue_length | float | extractor | vehicles |
| lane_occupancy | float | extractor | 0–1 |
| traffic_density | float | extractor | veh/km |
| number_of_arrivals | float | extractor | |
| number_of_departures | float | extractor | |
| congestion_score_t-1 | float | prev state | lag feature |
| congestion_score_t-2 | float | prev state | lag feature |
| congestion_score_t-3 | float | prev state | lag feature |
| direction_encoded | int | label enc | N/S/E/W → 0/1/2/3 |

---

## 3. Models

### 3.1 Linear Regression (Baseline)

- **Library:** scikit-learn
- **Purpose:** Interpretable lower bound
- **Preprocessing:** StandardScaler on all numeric features
- **Regularization:** Ridge (L2) for numerical stability

### 3.2 Random Forest Regressor

- **Library:** scikit-learn
- **Hyperparameters:** n_estimators=200, max_depth=15, min_samples_leaf=5
- **Tuning:** RandomizedSearchCV with 5-fold time-series CV
- **Feature importance:** permutation importance + built-in impurity

### 3.3 XGBoost Regressor

- **Library:** xgboost
- **Hyperparameters:** n_estimators=500, learning_rate=0.05, max_depth=6
- **Tuning:** Optuna with time-series-aware cross-validation
- **Feature importance:** SHAP values for explainability

### 3.4 LSTM (Optional)

- **Library:** Keras (TensorFlow backend)
- **Architecture:**
  ```
  Input(shape=(seq_len, n_features))
  → LSTM(64, return_sequences=True)
  → Dropout(0.2)
  → LSTM(32)
  → Dropout(0.2)
  → Dense(16, activation='relu')
  → Dense(1)  # regression output
  ```
- **Training:** Adam optimizer, MSE loss, EarlyStopping (patience=10)
- **Separate models** for each horizon (5/10/15 min)

### 3.5 GRU (Optional, comparison)

- Same architecture as LSTM with GRU cells

---

## 4. Training Strategy

### 4.1 Data Splitting

- Time-series aware split (NO random shuffle)
- 70% train / 15% validation / 15% test
- Validation used for hyperparameter tuning
- Test set used ONCE for final evaluation

### 4.2 Cross-Validation

- `TimeSeriesSplit(n_splits=5)` from scikit-learn
- No data leakage across time boundaries

### 4.3 Feature Preprocessing Pipeline

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, LabelEncoder

pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model', XGBRegressor(...))
])
```

Preprocessing parameters fitted on training set only, then applied to val/test.

---

## 5. Evaluation Metrics

| Metric | Formula | Notes |
|--------|---------|-------|
| MAE | mean(|y - ŷ|) | Easy to interpret, same units as target |
| RMSE | sqrt(mean((y - ŷ)²)) | Penalizes large errors more |
| R² | 1 - SS_res/SS_tot | 1.0 = perfect, 0 = baseline mean |
| Accuracy | (TP+TN)/(all) | For level classification |
| F1 (macro) | harmonic mean of per-class F1 | Class-balanced |

### Per-horizon evaluation

Each horizon (5/10/15 min) evaluated separately — **do NOT aggregate across horizons**.

---

## 6. Model Versioning

```
experiments/results/models/
├── xgboost_h5_v1.pkl          # 5-min horizon, version 1
├── xgboost_h10_v1.pkl
├── xgboost_h15_v1.pkl
├── lstm_h5_v1.keras
└── metadata/
    ├── xgboost_h5_v1.json     # metrics, dataset hash, training timestamp
    └── ...
```

Metadata JSON schema:
```json
{
  "model_type": "xgboost",
  "horizon_minutes": 5,
  "version": 1,
  "trained_at": "2026-08-25T10:00:00Z",
  "dataset_hash": "sha256:...",
  "train_samples": 12000,
  "val_mae": 3.2,
  "val_rmse": 4.1,
  "val_r2": 0.87,
  "feature_names": ["hour", "vehicle_count", ...]
}
```

---

## 7. Feature Importance & Explainability

### XGBoost

- SHAP (SHapley Additive exPlanations) values computed for test set
- Top 10 features plotted and saved to `experiments/results/`

### Random Forest

- Permutation importance on validation set
- MDI (mean decrease in impurity) as secondary reference

### Linear Regression

- Coefficients tabulated directly — fully interpretable

---

## 8. Selection Criterion

**Do NOT select LSTM by assumption.** Select the model with the best val MAE on the held-out validation set. If XGBoost beats LSTM, XGBoost is deployed.

| Priority | Criterion |
|----------|-----------|
| 1 | Lowest validation MAE |
| 2 | Lowest validation RMSE |
| 3 | Inference latency < 50ms |
| 4 | Interpretability |

---

## 9. Synthetic Data Generation

When real video data is unavailable, a synthetic data generator (`datasets/generated/generate_traffic_data.py`) creates realistic traffic time series:

- Simulates daily traffic patterns (peak hours at 8:00 and 18:00)
- Adds weekend/weekday variation
- Adds Gaussian noise
- Generates anomalies (sudden surges)
- **Always clearly labelled as SYNTHETIC in metadata**

Do NOT present synthetic data as real-world measurements.

---

## 10. MLOps Practices

| Practice | Implementation |
|----------|---------------|
| Config files | `ml/configs/*.yaml` — no magic constants in code |
| Reproducibility | Random seeds fixed and logged in metadata |
| Artifact storage | `experiments/results/models/` |
| Pipeline | scikit-learn Pipeline for sklearn models |
| Dependency pinning | `backend/requirements.txt` exact versions |
| Evaluation report | Auto-generated markdown in `experiments/results/` |
