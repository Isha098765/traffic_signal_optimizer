"""
backend/app/models/traffic.py

SQLAlchemy models for intersections, observations, predictions, signal decisions, and simulation runs.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from backend.app.database.session import Base


class Intersection(Base):
    __tablename__ = "intersections"

    id = Column(String, primary_key=True, default="main_crossroads")
    name = Column(String, default="Central 4-Way Crossroads")
    latitude = Column(Float, default=28.6139)
    longitude = Column(Float, default=77.2090)
    config_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class TrafficObservationModel(Base):
    __tablename__ = "traffic_observations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    intersection_id = Column(String, ForeignKey("intersections.id"), default="main_crossroads")
    direction = Column(String)  # NORTH, SOUTH, EAST, WEST
    sim_time = Column(Float)
    vehicle_count = Column(Float)
    queue_length = Column(Float)
    average_speed_kmh = Column(Float)
    occupancy = Column(Float)
    density_veh_km = Column(Float)
    congestion_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)


class SignalDecisionModel(Base):
    __tablename__ = "signal_decisions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    intersection_id = Column(String, ForeignKey("intersections.id"), default="main_crossroads")
    sim_time = Column(Float)
    current_phase = Column(String)
    recommended_phase = Column(String)
    recommended_green_sec = Column(Float)
    reason = Column(Text)
    switched = Column(Boolean)
    ns_priority_score = Column(Float)
    ew_priority_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)


class SimulationRunModel(Base):
    __tablename__ = "simulation_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scenario = Column(String)
    controller_type = Column(String)  # fixed vs adaptive
    seed = Column(Integer, default=42)
    avg_waiting_time_sec = Column(Float)
    avg_queue_length = Column(Float)
    throughput = Column(Integer)
    avg_speed_kmh = Column(Float)
    total_stops = Column(Integer)
    completed_at = Column(DateTime, default=datetime.utcnow)
