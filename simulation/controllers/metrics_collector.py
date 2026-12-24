"""Turns SUMO's own trip output and per-second queue counts into summary metrics."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class RunMetrics:
    scenario: str
    controller: str
    seed: int
    vehicles_completed: int
    avg_waiting_time_sec: float   # time spent below 0.1 m/s
    max_waiting_time_sec: float
    avg_travel_time_sec: float
    avg_queue_length: float       # stopped vehicles on all approaches, first hour
    max_queue_length: int
    avg_stops_per_vehicle: float
    avg_speed_kmh: float
    teleports: int                # vehicles SUMO removed because they were stuck

    def to_dict(self) -> dict:
        return asdict(self)


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values) if values else 0.0


def summarise(tripinfo: Path, queues: list[int], teleports: int,
              scenario: str, controller: str, seed: int) -> RunMetrics:
    trips = [trip.attrib for trip in ET.parse(tripinfo).getroot().iter("tripinfo")]
    waits = [float(t["waitingTime"]) for t in trips]
    distance_m = sum(float(t["routeLength"]) for t in trips)
    duration_sec = sum(float(t["duration"]) for t in trips)
    return RunMetrics(
        scenario=scenario,
        controller=controller,
        seed=seed,
        vehicles_completed=len(trips),
        avg_waiting_time_sec=round(mean(waits), 2),
        max_waiting_time_sec=max(waits, default=0.0),
        avg_travel_time_sec=round(mean(float(t["duration"]) for t in trips), 2),
        avg_queue_length=round(mean(queues), 2),
        max_queue_length=max(queues, default=0),
        avg_stops_per_vehicle=round(mean(int(t["waitingCount"]) for t in trips), 3),
        avg_speed_kmh=round(distance_m / duration_sec * 3.6, 2) if duration_sec else 0.0,
        teleports=teleports,
    )
