"""
ml/training/train.py

Trains traffic congestion prediction models for +5min, +10min, and +15min horizons.
Saves model joblib artifacts to experiments/results/models/ and prints evaluation metrics.

Usage:
    python ml/training/train.py
"""

from __future__ import annotations
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

from ml.prediction.synthetic_data import generate_traffic_dataset


ROOT = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = ROOT / "experiments" / "results" / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = [
    "vehicle_count", "queue_length", "average_speed_kmh",
    "occupancy", "density_veh_km", "waiting_time_sec", "congestion_score_current"
]


def train_models():
    print("=" * 60)
    print("AI Traffic Optimizer — Congestion Prediction Model Training")
    print("=" * 60)

    # 1. Load or generate dataset
    data_csv = ROOT / "datasets" / "processed" / "synthetic_traffic_dataset.csv"
    if data_csv.exists():
        df = pd.read_csv(data_csv)
        print(f"[Train] Loaded dataset from {data_csv.name} ({len(df)} rows)")
    else:
        print("[Train] Generating synthetic traffic dataset...")
        df = generate_traffic_dataset(num_samples=4000)
        data_csv.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(data_csv, index=False)

    X = df[FEATURES]
    metrics_report = {}

    for h in [5, 10, 15]:
        target_col = f"target_congestion_{h}min"
        y = df[target_col]

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        print(f"\n--- Training Horizon: +{h}min ---")

        if HAS_XGB:
            model = XGBRegressor(
                n_estimators=300,
                learning_rate=0.05,
                max_depth=5,
                random_state=42,
                n_jobs=-1
            )
            model_name = "xgboost"
        else:
            model = RandomForestRegressor(
                n_estimators=150,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            model_name = "random_forest"

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        mae = float(mean_absolute_error(y_test, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        r2 = float(r2_score(y_test, y_pred))

        print(f"  Model: {model_name.upper()}")
        print(f"  MAE:  {mae:.3f}")
        print(f"  RMSE: {rmse:.3f}")
        print(f"  R²:   {r2:.3f}")

        # Save model artifact
        save_path = MODELS_DIR / f"{model_name}_horizon_{h}min.joblib"
        joblib.dump(model, save_path)
        print(f"  Saved model: {save_path.name}")

        metrics_report[f"horizon_{h}min"] = {
            "model_type": model_name,
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "r2_score": round(r2, 4),
            "num_train": len(X_train),
            "num_test": len(X_test),
        }

    # Save metrics report JSON
    report_path = MODELS_DIR / "training_metrics.json"
    report_path.write_text(json.dumps(metrics_report, indent=2), encoding="utf-8")
    print(f"\n[DONE] Saved training metrics to {report_path.name}")


if __name__ == "__main__":
    train_models()
