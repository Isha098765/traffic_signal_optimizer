"""
tests/api/test_backend.py

API integration tests using FastAPI TestClient.
"""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.main import app

client = TestClient(app)


def test_root():
    res = client.get("/")
    assert res.status_code == 200
    assert "operational" in res.json()["message"]


def test_intersection_state():
    res = client.get("/api/v1/intersections/main/state")
    assert res.status_code == 200
    data = res.json()
    assert "directions" in data
    assert "NORTH" in data["directions"]


def test_predictions():
    res = client.get("/api/v1/predictions")
    assert res.status_code == 200
    preds = res.json()
    assert len(preds) == 4


def test_benchmark():
    res = client.get("/api/v1/experiments/benchmark?scenario=north_heavy")
    assert res.status_code == 200
    data = res.json()
    assert data["scenario"] == "north_heavy"
    assert "improvement_waiting_time_pct" in data
