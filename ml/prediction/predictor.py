"""Forecasts congestion scores (0-100) with the trained XGBoost models."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from xgboost import XGBRegressor

from ml.optimization.heuristic_optimizer import DirectionState, TrafficState


class CongestionPredictor:
    HORIZONS = (5, 10, 15)
    FEATURE_NAMES = [
        "vehicle_count", "queue_length", "average_speed_kmh",
        "occupancy", "density_veh_km", "waiting_time_sec", "congestion_score_current",
    ]

    def __init__(self, models_dir: Path):
        self.models = {}
        for minutes in self.HORIZONS:
            model = XGBRegressor()
            model.load_model(models_dir / f"xgboost_horizon_{minutes}min.json")
            self.models[minutes] = model

    def _forecast(self, minutes: int, approaches: list[DirectionState]) -> list[float]:
        features = np.array([[
            d.vehicle_count, d.queue_length, d.average_speed_kmh, d.occupancy,
            d.density_veh_km, d.waiting_time_sec, d.congestion_score,
        ] for d in approaches])
        return [round(float(v), 1) for v in np.clip(self.models[minutes].predict(features), 0, 100)]

    def predict_direction(self, approach: DirectionState) -> dict[str, float]:
        return {f"{m}min": self._forecast(m, [approach])[0] for m in self.HORIZONS}

    def predict(self, state: TrafficState) -> TrafficState:
        """Fill in the 5-minute forecast for every approach."""
        approaches = [state.north, state.south, state.east, state.west]
        for approach, score in zip(approaches, self._forecast(5, approaches)):
            approach.predicted_score_5min = score
        return state
