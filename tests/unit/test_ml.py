"""
tests/unit/test_ml.py

Unit tests for heuristic signal optimizer, feature extractor, and predictor.
"""

import pytest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.optimization.heuristic_optimizer import HeuristicOptimizer, TrafficState, DirectionState
from ml.prediction.predictor import CongestionPredictor
from ml.features.congestion import CongestionEstimator


def test_heuristic_optimizer():
    opt = HeuristicOptimizer()
    state = TrafficState(
        sim_time=100.0,
        north=DirectionState("NORTH", queue_length=25.0, waiting_time_sec=80.0, predicted_score_5min=75.0),
        south=DirectionState("SOUTH", queue_length=20.0, waiting_time_sec=60.0, predicted_score_5min=60.0),
        east=DirectionState("EAST", queue_length=5.0, waiting_time_sec=15.0, predicted_score_5min=20.0),
        west=DirectionState("WEST", queue_length=4.0, waiting_time_sec=10.0, predicted_score_5min=15.0),
    )

    decision = opt.optimize(state=state, current_phase="EW", elapsed_green_sec=20.0)
    assert decision.recommended_phase == "NS"
    assert decision.switched is True
    assert decision.ns_priority_score > decision.ew_priority_score


def test_congestion_estimator():
    est = CongestionEstimator()
    ds = DirectionState("NORTH", vehicle_count=30, queue_length=20, average_speed_kmh=15, occupancy=0.5, density_veh_km=60)
    score = est.score_direction(ds)
    assert 0.0 <= score <= 100.0
    assert score > 30.0


def test_predictor():
    pred = CongestionPredictor(models_dir=ROOT / "experiments" / "results" / "models")
    ds = DirectionState("NORTH", vehicle_count=15, queue_length=10, average_speed_kmh=25, occupancy=0.3, density_veh_km=30, congestion_score=40.0)
    res = pred.predict_direction(ds)
    assert "5min" in res
    assert "10min" in res
    assert "15min" in res
