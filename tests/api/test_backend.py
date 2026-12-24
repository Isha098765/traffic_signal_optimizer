import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)
BENCHMARK = json.loads(
    (Path(__file__).resolve().parents[2] / "experiments/results/benchmark.json").read_text())


def test_state_comes_from_the_recorded_run():
    state = client.get("/api/v1/intersections/main/state").json()
    assert set(state["directions"]) == {"NORTH", "SOUTH", "EAST", "WEST"}
    assert "Recorded SUMO run" in state["source"]


def test_predictions_cover_all_approaches():
    assert len(client.get("/api/v1/predictions").json()) == 4


def test_benchmark_matches_the_saved_runs():
    results = client.get("/api/v1/experiments/benchmark").json()["results"]
    for scenario, controllers in results.items():
        waits = [r["avg_waiting_time_sec"] for r in BENCHMARK["runs"]
                 if (r["scenario"], r["controller"]) == (scenario, "adaptive")]
        assert controllers["adaptive"]["avg_waiting_time_sec"] == pytest.approx(sum(waits) / len(waits), abs=0.01)


def test_simulation_endpoint_runs_sumo():
    pytest.importorskip("traci")
    body = {"scenario": "low", "controller": "adaptive", "seed": 1}
    result = client.post("/api/v1/simulation/run", json=body).json()
    saved = next(r for r in BENCHMARK["runs"]
                 if (r["scenario"], r["controller"], r["seed"]) == ("low", "adaptive", 1))
    assert result["vehicles_completed"] == saved["vehicles_completed"]


def test_unknown_scenario_is_rejected():
    assert client.post("/api/v1/simulation/run", json={"scenario": "moon"}).status_code == 422
