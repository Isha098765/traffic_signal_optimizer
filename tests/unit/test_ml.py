from pathlib import Path

import pytest

from ml.detection.detect import process_frames
from ml.detection.detector import DetectionRecord, Detector
from ml.features.congestion import CongestionEstimator
from ml.optimization.heuristic_optimizer import DirectionState, HeuristicOptimizer, TrafficState
from ml.prediction.predictor import CongestionPredictor

ROOT = Path(__file__).resolve().parent.parent.parent


def busy_north():
    return TrafficState(
        sim_time=100,
        north=DirectionState("NORTH", queue_length=25, waiting_time_sec=80),
        south=DirectionState("SOUTH", queue_length=20, waiting_time_sec=60),
        east=DirectionState("EAST", queue_length=5, waiting_time_sec=15),
        west=DirectionState("WEST", queue_length=4, waiting_time_sec=10),
    )


def test_optimizer_gives_green_to_the_longer_queue():
    decision = HeuristicOptimizer().optimize(busy_north(), "EW", elapsed_green_sec=20)
    assert decision.switched and decision.recommended_phase == "NS"


def test_optimizer_respects_minimum_green():
    decision = HeuristicOptimizer().optimize(busy_north(), "EW", elapsed_green_sec=5)
    assert not decision.switched and decision.recommended_phase == "EW"


def test_optimizer_respects_maximum_green():
    decision = HeuristicOptimizer().optimize(busy_north(), "NS", elapsed_green_sec=90)
    assert decision.switched and decision.recommended_phase == "EW"


def test_congestion_score_rises_with_the_queue():
    estimator = CongestionEstimator()
    quiet = DirectionState("NORTH", queue_length=1, average_speed_kmh=45, density_veh_km=5)
    busy = DirectionState("NORTH", queue_length=20, average_speed_kmh=10, density_veh_km=60)
    assert 0 <= estimator.score_direction(quiet) < estimator.score_direction(busy) <= 100


def test_predictor_uses_a_model_for_each_horizon():
    predictor = CongestionPredictor(ROOT / "experiments" / "results" / "models")
    assert set(predictor.models) == {5, 10, 15}
    quiet = predictor.predict_direction(DirectionState("NORTH", vehicle_count=2, average_speed_kmh=48, congestion_score=6))
    busy = predictor.predict_direction(DirectionState(
        "NORTH", vehicle_count=40, queue_length=50, average_speed_kmh=5, occupancy=1,
        density_veh_km=120, waiting_time_sec=550, congestion_score=95))
    assert set(quiet) == {"5min", "10min", "15min"}
    assert all(0 < quiet[k] < busy[k] <= 100 for k in quiet)


def test_a_moving_vehicle_keeps_its_track_id():
    class OneCar(Detector):
        def detect(self, frame, frame_index=0, timestamp_sec=0.0):
            x = 100 + frame_index * 5
            return [DetectionRecord(frame_index, timestamp_sec, (x, 50, x + 60, 90), 0.9, 2, "car")]

    records = process_frames([None] * 10, OneCar(), fps=30)
    assert len(records) == 10
    assert {r["track_id"] for r in records} == {1}


def test_video_detection_without_yolo_fails_instead_of_inventing_vehicles(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules, "ultralytics", None)
    from ml.detection.yolo_detector import YOLOv8Detector
    with pytest.raises(RuntimeError):
        YOLOv8Detector()
