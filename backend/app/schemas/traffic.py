"""
backend/app/schemas/traffic.py

Pydantic schemas for API request and response bodies.
"""

from typing import Dict, Literal

from pydantic import BaseModel, Field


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
    decision: "SignalDecisionResponse"
    source: str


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
    scenario: Literal["low", "balanced", "north_heavy", "east_heavy", "peak_hour", "surge", "uneven"] = "balanced"
    controller: Literal["fixed", "fixed_tuned", "adaptive", "adaptive_ml"] = "adaptive"
    seed: int = Field(42, ge=0, le=1_000_000)


class SimulationRunResponse(BaseModel):
    scenario: str
    controller: str
    seed: int
    vehicles_completed: int
    avg_waiting_time_sec: float
    max_waiting_time_sec: float
    avg_travel_time_sec: float
    avg_queue_length: float
    max_queue_length: int
    avg_stops_per_vehicle: float
    avg_speed_kmh: float
    teleports: int
