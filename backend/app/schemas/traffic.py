"""
backend/app/schemas/traffic.py

Pydantic schemas for API request and response bodies.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class DirectionMetric(BaseModel):
    direction: str
    vehicle_count: float
    queue_length: float
    average_speed_kmh: float
    occupancy: float
    density_veh_km: float
    congestion_score: float
    predicted_score_5min: float = 0.0


class IntersectionStateResponse(BaseModel):
    sim_time: float
    current_phase: str
    active_green_sec: float
    directions: Dict[str, DirectionMetric]


class SignalDecisionResponse(BaseModel):
    sim_time: float
    current_phase: str
    recommended_phase: str
    recommended_green_sec: float
    next_phase: str
    reason: str
    expected_queue_reduction: float
    switched: bool
    ns_priority_score: float
    ew_priority_score: float


class PredictionResponse(BaseModel):
    direction: str
    current_score: float
    forecast_5min: float
    forecast_10min: float
    forecast_15min: float
    risk_level: str


class SimulationRunRequest(BaseModel):
    scenario: str = "balanced"
    controller: str = "adaptive"  # fixed vs adaptive
    seed: int = 42
    duration_sec: int = 600


class SimulationRunResponse(BaseModel):
    run_id: str
    scenario: str
    controller: str
    seed: int
    avg_waiting_time_sec: float
    avg_queue_length: float
    throughput: int
    avg_speed_kmh: float
    total_stops: int
    summary: str


class BenchmarkComparisonResponse(BaseModel):
    scenario: str
    fixed: dict
    adaptive: dict
    improvement_waiting_time_pct: float
    improvement_queue_length_pct: float
