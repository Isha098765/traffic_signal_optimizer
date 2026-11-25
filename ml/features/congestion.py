"""
ml/features/congestion.py

Formulaic 0–100 congestion index score estimator.
Formula:
    score = w_density * density_norm + w_queue * queue_norm + w_speed * (1 - speed_norm) + w_occ * occ_norm
    score_0_100 = min(100, max(0, score * 100))
"""

from __future__ import annotations
import yaml
from pathlib import Path
from typing import Dict

from ml.optimization.heuristic_optimizer import DirectionState


class CongestionEstimator:
    """Computes formulaic 0-100 congestion score for a direction or intersection."""

    DEFAULT_WEIGHTS = {
        "density": 0.30,
        "queue": 0.30,
        "speed": 0.25,
        "occupancy": 0.15,
    }

    MAX_DENSITY = 120.0    # veh/km
    MAX_QUEUE = 50.0       # vehicles
    MAX_SPEED = 60.0       # km/h
    MAX_OCCUPANCY = 1.0    # fraction

    def __init__(self, config_path: Path | None = None):
        self.weights = self.DEFAULT_WEIGHTS.copy()
        if config_path and config_path.exists():
            self._load_config(config_path)

    def _load_config(self, path: Path):
        try:
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            cg = data.get("congestion", {})
            self.weights = cg.get("weights", self.weights)
            norm = cg.get("normalization", {})
            self.MAX_DENSITY = norm.get("max_density_veh_km", self.MAX_DENSITY)
            self.MAX_QUEUE = norm.get("max_queue_vehicles", self.MAX_QUEUE)
            self.MAX_SPEED = norm.get("max_speed_kmh", self.MAX_SPEED)
            self.MAX_OCCUPANCY = norm.get("max_occupancy", self.MAX_OCCUPANCY)
        except Exception as e:
            print(f"[CongestionEstimator] Warning loading {path}: {e}")

    def score_direction(self, ds: DirectionState) -> float:
        """Calculate 0-100 congestion score for a single direction."""
        d_norm = min(1.0, max(0.0, ds.density_veh_km / self.MAX_DENSITY))
        q_norm = min(1.0, max(0.0, ds.queue_length / self.MAX_QUEUE))
        s_norm = min(1.0, max(0.0, ds.average_speed_kmh / self.MAX_SPEED))
        o_norm = min(1.0, max(0.0, ds.occupancy / self.MAX_OCCUPANCY))

        score = (
            self.weights["density"] * d_norm +
            self.weights["queue"] * q_norm +
            self.weights["speed"] * (1.0 - s_norm) +
            self.weights["occupancy"] * o_norm
        )
        return float(min(100.0, max(0.0, score * 100.0)))
