"""
ml/features/extractor.py

Rolling window traffic feature extractor.
Computes traffic count, queue length, average speed, occupancy, density, and headway.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict
import numpy as np

from ml.optimization.heuristic_optimizer import DirectionState, TrafficState


@dataclass
class TrafficObservation:
    """Raw traffic measurement observation."""
    sim_time: float
    direction: str
    vehicle_count: float
    queue_length: float
    average_speed_kmh: float
    occupancy: float
    density_veh_km: float
    stopped_count: float
    waiting_time_sec: float

    def to_direction_state(self, predicted_score_5min: float = 0.0) -> DirectionState:
        return DirectionState(
            direction=self.direction,
            vehicle_count=self.vehicle_count,
            queue_length=self.queue_length,
            average_speed_kmh=self.average_speed_kmh,
            occupancy=self.occupancy,
            density_veh_km=self.density_veh_km,
            stopped_count=self.stopped_count,
            waiting_time_sec=self.waiting_time_sec,
            predicted_score_5min=predicted_score_5min,
        )


class FeatureExtractor:
    """Computes directional features over time windows."""

    def __init__(self, window_seconds: float = 30.0):
        self.window_seconds = window_seconds
        self.history: Dict[str, List[dict]] = {
            "NORTH": [], "SOUTH": [], "EAST": [], "WEST": []
        }

    def update_from_sumo(self, traci_module, sim_time: float) -> TrafficState:
        """
        Extract features directly from SUMO TraCI simulation state.
        """
        state = TrafficState(sim_time=sim_time)
        directions = {
            "NORTH": ["north_in_0", "north_in_1"],
            "SOUTH": ["south_in_0", "south_in_1"],
            "EAST":  ["east_in_0",  "east_in_1"],
            "WEST":  ["west_in_0",  "west_in_1"],
        }

        for dir_name, lane_ids in directions.items():
            tot_vehs = 0
            tot_stopped = 0
            speeds = []
            waiting_time = 0.0
            occ_sum = 0.0

            for lane in lane_ids:
                try:
                    num_v = traci_module.lane.getLastStepVehicleNumber(lane)
                    num_s = traci_module.lane.getLastStepHaltingNumber(lane)
                    mean_spd = traci_module.lane.getLastStepMeanSpeed(lane) * 3.6  # m/s -> km/h
                    occ = traci_module.lane.getLastStepOccupancy(lane) * 100.0     # %
                    tot_vehs += num_v
                    tot_stopped += num_s
                    speeds.append(mean_spd)
                    occ_sum += occ
                except Exception:
                    pass

            avg_spd = float(np.mean(speeds)) if speeds else 30.0
            queue_len = float(tot_stopped)
            density = float(tot_vehs) / 0.6  # 300m * 2 lanes = 0.6 lane-km
            occ_val = min(100.0, float(occ_sum) / max(1, len(lane_ids)))

            ds = getattr(state, dir_name.lower())
            ds.vehicle_count = float(tot_vehs)
            ds.queue_length = queue_len
            ds.average_speed_kmh = avg_spd
            ds.stopped_count = float(tot_stopped)
            ds.density_veh_km = density
            ds.occupancy = occ_val / 100.0
            ds.waiting_time_sec = queue_len * 12.0

        return state
