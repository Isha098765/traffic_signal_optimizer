"""
ml/prediction/predictor.py

Real-time congestion predictor module.
Loads trained models (XGBoost / Random Forest) and predicts congestion scores
for +5min, +10min, and +15min horizons.
"""

from __future__ import annotations
import joblib
from pathlib import Path
from typing import Dict
import numpy as np

from ml.optimization.heuristic_optimizer import TrafficState, DirectionState


class CongestionPredictor:
    """Predicts future congestion scores (+5m, +10m, +15m) per approach direction."""

    FEATURE_NAMES = [
        "vehicle_count", "queue_length", "average_speed_kmh",
        "occupancy", "density_veh_km", "waiting_time_sec", "congestion_score_current"
    ]

    def __init__(self, models_dir: Path | None = None):
        self.models: Dict[int, any] = {}
        if models_dir and models_dir.exists():
            self.load_models(models_dir)

    def load_models(self, models_dir: Path):
        """Load trained models for 5, 10, 15 minute horizons."""
        for h in [5, 10, 15]:
            path = models_dir / f"xgboost_horizon_{h}min.joblib"
            if not path.exists():
                path = models_dir / f"random_forest_horizon_{h}min.joblib"
            if path.exists():
                try:
                    self.models[h] = joblib.load(path)
                    print(f"[CongestionPredictor] Loaded model for +{h}min from {path.name}")
                except Exception as e:
                    print(f"[CongestionPredictor] Warning loading {path}: {e}")

    def predict_direction(self, ds: DirectionState) -> Dict[str, float]:
        """
        Predict +5m, +10m, +15m congestion scores for a direction state.
        Returns dict: {'5min': score, '10min': score, '15min': score}
        """
        feats = np.array([[
            ds.vehicle_count,
            ds.queue_length,
            ds.average_speed_kmh,
            ds.occupancy,
            ds.density_veh_km,
            ds.waiting_time_sec,
            ds.congestion_score,
        ]])

        res = {}
        for h in [5, 10, 15]:
            if h in self.models:
                pred = float(self.models[h].predict(feats)[0])
            else:
                # Analytic fallback prediction if model file not present yet
                trend = 1.0 + (ds.queue_length / 40.0) * (h / 15.0)
                pred = min(100.0, max(0.0, ds.congestion_score * trend))
            res[f"{h}min"] = float(round(pred, 1))

        return res

    def predict(self, state: TrafficState) -> TrafficState:
        """
        Populate predicted_score_5min in all direction states of TrafficState.
        """
        for d_name in ["north", "south", "east", "west"]:
            ds = getattr(state, d_name)
            preds = self.predict_direction(ds)
            ds.predicted_score_5min = preds["5min"]
        return state
