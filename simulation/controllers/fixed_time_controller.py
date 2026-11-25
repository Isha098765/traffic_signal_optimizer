"""
simulation/controllers/fixed_time_controller.py

Fixed-time traffic signal controller.
Uses hardcoded 45s NS / 45s EW cycle regardless of traffic conditions.
This is the BASELINE that the adaptive controller is compared against.

Usage (standalone, no SUMO required):
    python simulation/controllers/fixed_time_controller.py --demo

Usage (with SUMO via TraCI):
    python simulation/run_simulation.py --controller fixed --scenario balanced
"""

from __future__ import annotations

import argparse
import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SignalPhase:
    """Represents a single signal phase."""
    phase_id: str          # "NS" or "EW"
    green_duration: float  # seconds
    yellow_duration: float = 3.0
    all_red_duration: float = 2.0

    @property
    def total_duration(self) -> float:
        return self.green_duration + self.yellow_duration + self.all_red_duration


@dataclass
class SignalCycle:
    """Complete signal cycle: Phase A → yellow → all-red → Phase B → yellow → all-red."""
    phases: list[SignalPhase]

    @property
    def total_cycle_time(self) -> float:
        return sum(p.total_duration for p in self.phases)


@dataclass
class SignalState:
    """Current state of the signal controller."""
    current_phase_id: str
    phase_started_at: float  # simulation time in seconds
    sumo_phase_index: int    # SUMO internal phase index (0=NS green, 1=NS yellow, ...)
    elapsed_sec: float = 0.0
    cycle_count: int = 0

    def remaining(self, green_duration: float) -> float:
        return max(0.0, green_duration - self.elapsed_sec)


class FixedTimeController:
    """
    Fixed-time traffic signal controller.

    Signal program (hardcoded):
        Phase NS (North/South Green): 45 seconds green
        Phase NS Yellow:               3 seconds
        All Red:                        2 seconds
        Phase EW (East/West Green):   45 seconds green
        Phase EW Yellow:               3 seconds
        All Red:                        2 seconds
        Total cycle:                  100 seconds
    """

    # SUMO phase state strings (8 lanes: NL, NT, SL, ST, EL, ET, WL, WT)
    SUMO_PHASES = [
        ("GGrrGGrr", 45, "NS_GREEN"),    # index 0: NS green
        ("yyrryyrr", 3,  "NS_YELLOW"),   # index 1: NS yellow
        ("rrrrrrrr", 2,  "ALL_RED_1"),   # index 2: all red
        ("rrGGrrGG", 45, "EW_GREEN"),    # index 3: EW green
        ("rryyrryy", 3,  "EW_YELLOW"),   # index 4: EW yellow
        ("rrrrrrrr", 2,  "ALL_RED_2"),   # index 5: all red
    ]

    NS_GREEN_SEC = 45.0
    EW_GREEN_SEC = 45.0
    YELLOW_SEC = 3.0
    ALL_RED_SEC = 2.0

    def __init__(self, tl_id: str = "center"):
        self.tl_id = tl_id
        self._sim_time = 0.0
        self._current_phase_index = 0
        self._phase_elapsed = 0.0
        self._decisions: list[dict] = []

    # ── SUMO TraCI interface ──────────────────────────────────────

    def initialize(self, traci) -> None:
        """Set the fixed-time program in SUMO via TraCI."""
        import traci as tc
        tc.trafficlight.setProgram(self.tl_id, "fixed")
        tc.trafficlight.setPhase(self.tl_id, 0)
        print(f"[FixedTimeController] Initialized TL '{self.tl_id}' with fixed program.")

    def step(self, traci, sim_time: float) -> None:
        """
        Called every simulation step.
        Fixed-time: SUMO handles phase switching automatically via tlLogic XML.
        We just log the current state.
        """
        self._sim_time = sim_time
        phase_idx = traci.trafficlight.getPhase(self.tl_id)
        self._current_phase_index = phase_idx

    def get_current_phase_name(self) -> str:
        """Return human-readable phase name."""
        _, _, name = self.SUMO_PHASES[self._current_phase_index]
        return name

    # ── Standalone demo (no SUMO) ──────────────────────────────────

    def run_demo(self, duration_sec: int = 300) -> None:
        """
        Demonstrate fixed-time cycle logic without SUMO.
        Shows what the controller WOULD do over time.
        """
        print("=" * 60)
        print("FIXED-TIME CONTROLLER — Demo Mode (no SUMO)")
        print(f"Running for {duration_sec} seconds of simulation time")
        print(f"Cycle: NS={self.NS_GREEN_SEC}s green, EW={self.EW_GREEN_SEC}s green")
        print("=" * 60)

        phase_sequence = [
            ("NS", "GREEN",  self.NS_GREEN_SEC),
            ("NS", "YELLOW", self.YELLOW_SEC),
            ("--", "ALL_RED", self.ALL_RED_SEC),
            ("EW", "GREEN",  self.EW_GREEN_SEC),
            ("EW", "YELLOW", self.YELLOW_SEC),
            ("--", "ALL_RED", self.ALL_RED_SEC),
        ]

        sim_time = 0.0
        cycle = 0
        phase_idx = 0

        print(f"\n{'Time':>8} {'Cycle':>6} {'Phase':>6} {'State':>8} {'Duration':>10}")
        print("-" * 50)

        while sim_time < duration_sec:
            phase_id, state, duration = phase_sequence[phase_idx]
            print(f"{sim_time:8.1f} {cycle:6d} {phase_id:>6} {state:>8} {duration:>10.1f}s")

            sim_time += duration
            phase_idx = (phase_idx + 1) % len(phase_sequence)
            if phase_idx == 0:
                cycle += 1

        cycle_time = self.NS_GREEN_SEC + self.EW_GREEN_SEC + 2*(self.YELLOW_SEC + self.ALL_RED_SEC)
        print(f"\nCycle time: {cycle_time:.0f}s | Cycles in {duration_sec}s: {duration_sec/cycle_time:.1f}")
        print("[FixedTimeController] Demo complete.")

    def get_statistics(self) -> dict:
        """Return controller statistics."""
        _, _, name = self.SUMO_PHASES[self._current_phase_index]
        return {
            "controller": "fixed_time",
            "tl_id": self.tl_id,
            "current_phase": name,
            "sim_time": self._sim_time,
            "ns_green_sec": self.NS_GREEN_SEC,
            "ew_green_sec": self.EW_GREEN_SEC,
            "cycle_time_sec": self.NS_GREEN_SEC + self.EW_GREEN_SEC + 2*(self.YELLOW_SEC + self.ALL_RED_SEC),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fixed-Time Traffic Signal Controller")
    parser.add_argument("--demo", action="store_true", help="Run standalone demo (no SUMO)")
    parser.add_argument("--duration", type=int, default=300, help="Demo duration in seconds")
    args = parser.parse_args()

    ctrl = FixedTimeController()

    if args.demo:
        ctrl.run_demo(duration_sec=args.duration)
    else:
        print("Use --demo for standalone mode, or run via simulation/run_simulation.py")
        print("Example: python simulation/controllers/fixed_time_controller.py --demo")
