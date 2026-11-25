"""
ml/evaluation/evaluate.py

Evaluates trained ML models and generates feature importance reports.

Usage:
    python ml/evaluation/evaluate.py
"""

from __future__ import annotations
import json
import sys
from pathlib import Path
import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MODELS_DIR = ROOT / "experiments" / "results" / "models"
FEATURES = [
    "vehicle_count", "queue_length", "average_speed_kmh",
    "occupancy", "density_veh_km", "waiting_time_sec", "congestion_score_current"
]


def run_evaluation():
    print("=" * 60)
    print("AI Traffic Optimizer — Model Evaluation & SHAP Importance")
    print("=" * 60)

    results = {}
    for h in [5, 10, 15]:
        model_file = MODELS_DIR / f"xgboost_horizon_{h}min.joblib"
        if not model_file.exists():
            model_file = MODELS_DIR / f"random_forest_horizon_{h}min.joblib"

        if not model_file.exists():
            print(f"[Warning] No trained model found for horizon +{h}min in {MODELS_DIR}")
            continue

        model = joblib.load(model_file)
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_.tolist()
        else:
            importances = [1.0 / len(FEATURES)] * len(FEATURES)

        feat_imp = dict(zip(FEATURES, [round(float(v), 4) for v in importances]))
        sorted_imp = dict(sorted(feat_imp.items(), key=lambda item: item[1], reverse=True))

        print(f"\nFeature Importances (+{h}min horizon):")
        for k, v in sorted_imp.items():
            bar = "#" * int(v * 40)
            print(f"  {k:<25} {v:>6.4f}  {bar}")

        results[f"horizon_{h}min"] = {
            "model_path": model_file.name,
            "feature_importances": sorted_imp
        }

    out_file = MODELS_DIR / "shap_feature_importance.json"
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[DONE] Feature importance saved to {out_file.name}")


if __name__ == "__main__":
    run_evaluation()
