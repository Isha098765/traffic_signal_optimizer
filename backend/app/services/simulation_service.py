"""Serves saved SUMO results, replays a recorded run, and starts new runs on request."""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from ml.optimization.heuristic_optimizer import DirectionState
from ml.prediction.predictor import CongestionPredictor

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "experiments" / "results"

RISK_LEVELS = [(25, "LOW"), (50, "MODERATE"), (75, "HIGH")]


def reduction_pct(before: float, after: float) -> float:
    return round((before - after) / before * 100, 1) if before else 0.0


class SimulationService:
    def __init__(self):
        self.predictor = CongestionPredictor(RESULTS / "models")
        self.replay = json.loads((RESULTS / "replay.json").read_text())
        self.benchmark = json.loads((RESULTS / "benchmark.json").read_text())
        self.started = time.monotonic()
        self.run_lock = threading.Lock()

    def _forecast(self, metrics: dict) -> dict[str, float]:
        return self.predictor.predict_direction(DirectionState(**metrics))

    def _frame(self) -> dict:
        frames = self.replay["frames"]
        return frames[int(time.monotonic() - self.started) % len(frames)]

    def get_state(self) -> dict:
        """The recorded second of the SUMO run that matches the time since startup."""
        frame = self._frame()
        directions = {
            name: {**metrics, "predicted_score_5min": self._forecast(metrics)["5min"]}
            for name, metrics in frame["directions"].items()
        }
        return {
            **frame, "directions": directions,
            "source": f"Recorded SUMO run ({self.replay['scenario']}, seed {self.replay['seed']})",
        }

    def get_predictions(self) -> list[dict]:
        rows = []
        for name, metrics in self._frame()["directions"].items():
            forecast = self._forecast(metrics)
            risk = next((label for limit, label in RISK_LEVELS if forecast["5min"] <= limit), "SEVERE")
            rows.append({
                "direction": name,
                "current_score": metrics["congestion_score"],
                "forecast_5min": forecast["5min"],
                "forecast_10min": forecast["10min"],
                "forecast_15min": forecast["15min"],
                "risk_level": risk,
            })
        return rows

    def get_feature_importance(self) -> dict:
        data = json.loads((RESULTS / "models" / "feature_importance.json").read_text())
        values = data["horizon_5min"]["feature_importances"]
        return {"features": [{"feature": k, "importance": v} for k, v in values.items()]}

    def get_benchmark(self) -> dict:
        results = {
            scenario: {
                **controllers,
                "waiting_reduction_pct": {
                    baseline: reduction_pct(controllers[baseline]["avg_waiting_time_sec"],
                                            controllers["adaptive"]["avg_waiting_time_sec"])
                    for baseline in ("fixed", "fixed_tuned")
                },
            }
            for scenario, controllers in self.benchmark["results"].items()
        }
        return {"source": self.benchmark["source"], "seeds": self.benchmark["seeds"], "results": results}

    def run(self, scenario: str, controller: str, seed: int) -> dict:
        """Run SUMO now. TraCI allows one run at a time in this process."""
        from simulation.run_simulation import run
        with self.run_lock:
            return run(scenario, controller, seed).to_dict()


simulation_service = SimulationService()
