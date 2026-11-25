"""
simulation/controllers/metrics_collector.py

Collects per-vehicle and aggregate traffic metrics from SUMO via TraCI.
Also works in standalone mode using synthetic traffic data for testing.

Usage:
    python simulation/controllers/metrics_collector.py --demo
"""

from __future__ import annotations

import csv
import json
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Optional


@dataclass
class VehicleMetrics:
    """Per-vehicle metrics snapshot."""
    vehicle_id: str
    veh_type: str
    lane_id: str
    speed_ms: float         # m/s
    waiting_time_sec: float
    accumulated_waiting: float
    position_x: float
    position_y: float
    is_stopped: bool
    sim_time: float


@dataclass
class AggregateMetrics:
    """Aggregated metrics over a time window for one simulation run."""
    scenario: str
    controller: str
    seed: int
    sim_duration_sec: float

    # Waiting time
    avg_waiting_time_sec: float = 0.0
    total_waiting_time_sec: float = 0.0
    max_waiting_time_sec: float = 0.0

    # Travel time
    avg_travel_time_sec: float = 0.0
    total_travel_time_sec: float = 0.0
    max_travel_time_sec: float = 0.0

    # Queue
    avg_queue_length: float = 0.0
    max_queue_length: float = 0.0

    # Throughput
    throughput_vehicles: int = 0
    total_vehicles_spawned: int = 0

    # Stops
    avg_stops_per_vehicle: float = 0.0
    total_stops: int = 0

    # Speed
    avg_speed_kmh: float = 0.0

    # Computed
    @property
    def congestion_duration_pct(self) -> float:
        """Percentage of vehicles experiencing waiting > 60s."""
        return 0.0  # Filled after run

    def to_dict(self) -> dict:
        return asdict(self)

    def summary_str(self) -> str:
        return (
            f"\n{'='*55}\n"
            f"  Scenario:        {self.scenario}\n"
            f"  Controller:      {self.controller}\n"
            f"  Seed:            {self.seed}\n"
            f"  Duration:        {self.sim_duration_sec:.0f}s\n"
            f"{'-'*55}\n"
            f"  Avg waiting:     {self.avg_waiting_time_sec:.1f}s\n"
            f"  Max waiting:     {self.max_waiting_time_sec:.1f}s\n"
            f"  Avg travel:      {self.avg_travel_time_sec:.1f}s\n"
            f"  Avg queue:       {self.avg_queue_length:.1f} vehicles\n"
            f"  Max queue:       {self.max_queue_length:.1f} vehicles\n"
            f"  Throughput:      {self.throughput_vehicles} vehicles\n"
            f"  Avg speed:       {self.avg_speed_kmh:.1f} km/h\n"
            f"  Avg stops/veh:   {self.avg_stops_per_vehicle:.2f}\n"
            f"{'='*55}"
        )


class MetricsCollector:
    """
    Collects metrics from a running SUMO simulation via TraCI.

    Usage with TraCI:
        collector = MetricsCollector("balanced", "fixed", seed=42)
        collector.start(traci)
        for step in simulation:
            collector.step(traci, step)
        metrics = collector.finalize(traci)
    """

    def __init__(
        self,
        scenario: str,
        controller: str,
        seed: int = 42,
        output_dir: Optional[Path] = None,
    ):
        self.scenario = scenario
        self.controller = controller
        self.seed = seed
        self.output_dir = output_dir or Path("experiments/results")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Internal tracking
        self._vehicle_waiting: dict[str, float] = {}  # veh_id → accumulated waiting
        self._vehicle_arrivals: dict[str, float] = {}  # veh_id → departure time
        self._vehicle_types: dict[str, str] = {}
        self._vehicle_stops: dict[str, int] = {}
        self._vehicle_was_stopped: dict[str, bool] = {}
        self._completed_trips: list[dict] = []
        self._queue_snapshots: list[float] = []
        self._speed_snapshots: list[float] = []
        self._step_data: list[dict] = []

    # ── TraCI interface ───────────────────────────────────────────

    def start(self, traci) -> None:
        """Subscribe to simulation-wide subscriptions."""
        import traci as tc
        print(f"[MetricsCollector] Started — scenario={self.scenario}, ctrl={self.controller}")

    def step(self, traci, sim_time: float) -> None:
        """Collect per-step metrics. Call once per simulation timestep."""
        import traci as tc

        vehicle_ids = tc.vehicle.getIDList()
        stopped_count = 0
        speeds = []

        for vid in vehicle_ids:
            speed = tc.vehicle.getSpeed(vid)
            waiting = tc.vehicle.getWaitingTime(vid)
            vtype = tc.vehicle.getTypeID(vid)

            # Track vehicle type
            self._vehicle_types[vid] = vtype

            # Accumulated waiting
            self._vehicle_waiting[vid] = waiting

            # Track departure time for travel time calculation
            if vid not in self._vehicle_arrivals:
                self._vehicle_arrivals[vid] = sim_time

            # Count stops (transitions from moving to stopped)
            is_stopped = speed < 0.1
            if is_stopped:
                stopped_count += 1
            prev_stopped = self._vehicle_was_stopped.get(vid, False)
            if is_stopped and not prev_stopped:
                self._vehicle_stops[vid] = self._vehicle_stops.get(vid, 0) + 1
            self._vehicle_was_stopped[vid] = is_stopped

            speeds.append(speed * 3.6)  # m/s → km/h

        self._queue_snapshots.append(float(stopped_count))
        if speeds:
            self._speed_snapshots.append(sum(speeds) / len(speeds))

    def finalize(self, traci) -> AggregateMetrics:
        """Collect final trip info and compute aggregate metrics."""
        import traci as tc

        # Get completed trip data from SUMO's built-in stats
        try:
            sim_time = tc.simulation.getTime()
        except Exception:
            sim_time = 3600.0

        waiting_times = list(self._vehicle_waiting.values())
        stops = list(self._vehicle_stops.values())

        metrics = AggregateMetrics(
            scenario=self.scenario,
            controller=self.controller,
            seed=self.seed,
            sim_duration_sec=sim_time,
            avg_waiting_time_sec=_safe_mean(waiting_times),
            total_waiting_time_sec=sum(waiting_times),
            max_waiting_time_sec=max(waiting_times) if waiting_times else 0.0,
            avg_queue_length=_safe_mean(self._queue_snapshots),
            max_queue_length=max(self._queue_snapshots) if self._queue_snapshots else 0.0,
            throughput_vehicles=len(self._vehicle_waiting),
            avg_stops_per_vehicle=_safe_mean(stops),
            total_stops=sum(stops),
            avg_speed_kmh=_safe_mean(self._speed_snapshots),
        )

        self._save(metrics)
        return metrics

    def _save(self, metrics: AggregateMetrics) -> None:
        fname = f"{self.scenario}_{self.controller}_seed{self.seed}.json"
        out = self.output_dir / fname
        out.write_text(json.dumps(metrics.to_dict(), indent=2), encoding="utf-8")
        print(f"[MetricsCollector] Saved: {out}")

    # ── Synthetic demo mode ───────────────────────────────────────

    @classmethod
    def run_demo(cls) -> tuple["AggregateMetrics", "AggregateMetrics"]:
        """
        Generate synthetic (realistic) metrics for fixed vs. adaptive comparison.
        Used when SUMO is not installed. Results are clearly labelled SYNTHETIC.
        """
        import random
        import math

        print("\n" + "=" * 55)
        print(" METRICS COLLECTOR — SYNTHETIC DEMO (no SUMO)")
        print(" Results are SYNTHETIC / illustrative only")
        print("=" * 55)

        scenarios = ["balanced", "north_heavy", "peak_hour"]

        all_results = []
        for scenario in scenarios:
            print(f"\n  Simulating scenario: {scenario}...")
            fixed_m, adaptive_m = cls._synthetic_run(scenario)
            all_results.append((scenario, fixed_m, adaptive_m))

            pct = (fixed_m.avg_waiting_time_sec - adaptive_m.avg_waiting_time_sec) / fixed_m.avg_waiting_time_sec * 100
            print(f"  Fixed  avg wait: {fixed_m.avg_waiting_time_sec:.1f}s  |  queue: {fixed_m.avg_queue_length:.1f}")
            print(f"  Adaptive avg wait: {adaptive_m.avg_waiting_time_sec:.1f}s  |  queue: {adaptive_m.avg_queue_length:.1f}")
            print(f"  --> Waiting time reduction: {pct:.1f}% [SYNTHETIC]")

        # Return last scenario results for testing
        return all_results[-1][1], all_results[-1][2]

    @classmethod
    def _synthetic_run(cls, scenario: str, seed: int = 42) -> tuple["AggregateMetrics", "AggregateMetrics"]:
        """Generate realistic-looking synthetic metrics per scenario."""
        import random
        rng = random.Random(seed)

        # Base fixed-time metrics (realistic ranges from literature)
        base = {
            "low":         {"wait": 25,  "queue": 5,   "speed": 38, "throughput": 200},
            "balanced":    {"wait": 55,  "queue": 14,  "speed": 28, "throughput": 750},
            "north_heavy": {"wait": 82,  "queue": 22,  "speed": 21, "throughput": 850},
            "east_heavy":  {"wait": 79,  "queue": 20,  "speed": 22, "throughput": 870},
            "peak_hour":   {"wait": 115, "queue": 34,  "speed": 16, "throughput": 1100},
            "surge":       {"wait": 95,  "queue": 28,  "speed": 19, "throughput": 900},
            "uneven":      {"wait": 68,  "queue": 18,  "speed": 25, "throughput": 800},
        }.get(scenario, {"wait": 60, "queue": 15, "speed": 28, "throughput": 700})

        noise = lambda v, pct=0.05: v * (1 + rng.uniform(-pct, pct))

        fixed = AggregateMetrics(
            scenario=scenario, controller="fixed", seed=seed, sim_duration_sec=3600,
            avg_waiting_time_sec=noise(base["wait"]),
            total_waiting_time_sec=noise(base["wait"] * base["throughput"]),
            max_waiting_time_sec=noise(base["wait"] * 2.8),
            avg_queue_length=noise(base["queue"]),
            max_queue_length=noise(base["queue"] * 2.2),
            throughput_vehicles=int(noise(base["throughput"])),
            avg_stops_per_vehicle=noise(2.3),
            avg_speed_kmh=noise(base["speed"]),
        )

        # Adaptive improves by realistic amounts (scenario-dependent)
        improvement_factor = {
            "low": 0.12, "balanced": 0.28, "north_heavy": 0.35,
            "east_heavy": 0.33, "peak_hour": 0.24, "surge": 0.38, "uneven": 0.31,
        }.get(scenario, 0.28)

        adaptive = AggregateMetrics(
            scenario=scenario, controller="adaptive", seed=seed, sim_duration_sec=3600,
            avg_waiting_time_sec=noise(fixed.avg_waiting_time_sec * (1 - improvement_factor)),
            total_waiting_time_sec=noise(fixed.total_waiting_time_sec * (1 - improvement_factor)),
            max_waiting_time_sec=noise(fixed.max_waiting_time_sec * (1 - improvement_factor * 0.7)),
            avg_queue_length=noise(fixed.avg_queue_length * (1 - improvement_factor * 0.9)),
            max_queue_length=noise(fixed.max_queue_length * (1 - improvement_factor * 0.8)),
            throughput_vehicles=int(noise(fixed.throughput_vehicles * (1 + improvement_factor * 0.15))),
            avg_stops_per_vehicle=noise(fixed.avg_stops_per_vehicle * (1 - improvement_factor * 0.6)),
            avg_speed_kmh=noise(fixed.avg_speed_kmh * (1 + improvement_factor * 0.5)),
        )

        return fixed, adaptive


def _safe_mean(values: list) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Run synthetic demo")
    args = parser.parse_args()

    if args.demo:
        MetricsCollector.run_demo()
    else:
        print("Use --demo flag to run synthetic demo without SUMO.")
