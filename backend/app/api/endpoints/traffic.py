"""API endpoints for the dashboard."""

from fastapi import APIRouter, HTTPException

from backend.app.schemas.traffic import (
    IntersectionStateResponse, PredictionResponse, SignalDecisionResponse,
    SimulationRunRequest, SimulationRunResponse,
)
from backend.app.services.simulation_service import simulation_service

router = APIRouter()


@router.get("/intersections/main/state", response_model=IntersectionStateResponse)
def get_intersection_state():
    """Current second of the recorded SUMO run."""
    return simulation_service.get_state()


@router.get("/predictions", response_model=list[PredictionResponse])
def get_congestion_predictions():
    """Model forecasts for 5, 10 and 15 minutes ahead."""
    return simulation_service.get_predictions()


@router.get("/predictions/feature-importance")
def get_feature_importance():
    """XGBoost feature importance for the 5-minute model."""
    return simulation_service.get_feature_importance()


@router.get("/signals/decision", response_model=SignalDecisionResponse)
def get_latest_signal_decision():
    return simulation_service.get_state()["decision"]


@router.post("/simulation/run", response_model=SimulationRunResponse)
def run_simulation(req: SimulationRunRequest):
    """Run one SUMO simulation and return what was measured. Takes a few seconds."""
    try:
        return simulation_service.run(req.scenario, req.controller, req.seed)
    except (ImportError, SystemExit) as error:
        raise HTTPException(503, "SUMO is not installed on the server. "
                                 "Run: pip install -r simulation/requirements.txt") from error


@router.get("/experiments/benchmark")
def get_benchmark():
    """Saved results from scripts/run_experiment.py."""
    return simulation_service.get_benchmark()
