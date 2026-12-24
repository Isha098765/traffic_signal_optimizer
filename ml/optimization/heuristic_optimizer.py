"""
ml/optimization/heuristic_optimizer.py

Weighted adaptive heuristic signal optimizer (Tier 1 / MVP).

Given a traffic state per direction and optional congestion predictions,
computes the best signal phase and green duration.

This is a pure Python module — no SUMO dependency.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional
import yaml
from pathlib import Path


# ─── Data Structures ──────────────────────────────────────────────────────────

@dataclass
class DirectionState:
    """Traffic state for a single approach direction."""
    direction: str               # NORTH / SOUTH / EAST / WEST
    vehicle_count: float = 0.0
    queue_length: float = 0.0   # vehicles
    average_speed_kmh: float = 0.0
    occupancy: float = 0.0      # 0–1
    density_veh_km: float = 0.0
    stopped_count: float = 0.0
    waiting_time_sec: float = 0.0
    congestion_score: float = 0.0   # 0–100 (current)
    predicted_score_5min: float = 0.0  # ML prediction


@dataclass
class TrafficState:
    """Full intersection traffic state."""
    sim_time: float
    north: DirectionState = field(default_factory=lambda: DirectionState("NORTH"))
    south: DirectionState = field(default_factory=lambda: DirectionState("SOUTH"))
    east: DirectionState  = field(default_factory=lambda: DirectionState("EAST"))
    west: DirectionState  = field(default_factory=lambda: DirectionState("WEST"))

    def get(self, direction: str) -> DirectionState:
        return getattr(self, direction.lower())

    @property
    def ns_pressure(self) -> float:
        return self.north.queue_length + self.south.queue_length

    @property
    def ew_pressure(self) -> float:
        return self.east.queue_length + self.west.queue_length


@dataclass
class SignalDecision:
    """Output of the signal optimizer."""
    sim_time: float
    current_phase: str            # "NS" or "EW"
    recommended_phase: str        # "NS" or "EW"
    recommended_green_sec: float
    next_phase: str
    reason: str
    expected_queue_reduction: float
    switched: bool
    ns_priority_score: float
    ew_priority_score: float
    optimizer_version: str = "heuristic-v1.0"

    def to_dict(self) -> dict:
        return {
            "sim_time": self.sim_time,
            "current_phase": self.current_phase,
            "recommended_phase": self.recommended_phase,
            "recommended_green_sec": round(self.recommended_green_sec, 1),
            "next_phase": self.next_phase,
            "reason": self.reason,
            "expected_queue_reduction": round(self.expected_queue_reduction, 1),
            "switched": self.switched,
            "ns_priority_score": round(self.ns_priority_score, 3),
            "ew_priority_score": round(self.ew_priority_score, 3),
            "optimizer_version": self.optimizer_version,
        }


# ─── Constraints ──────────────────────────────────────────────────────────────

@dataclass
class SignalConstraints:
    """Signal timing safety constraints — loaded from signal_constraints.yaml."""
    min_green_sec: float = 10.0
    max_green_sec: float = 90.0
    yellow_sec: float = 3.0
    all_red_sec: float = 2.0

    @classmethod
    def from_yaml(cls, path: Path) -> "SignalConstraints":
        with open(path, encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        sc = cfg.get("signal_constraints", {})
        return cls(
            min_green_sec=sc.get("min_green_sec", 10.0),
            max_green_sec=sc.get("max_green_sec", 90.0),
            yellow_sec=sc.get("yellow_sec", 3.0),
            all_red_sec=sc.get("all_red_sec", 2.0),
        )

    @classmethod
    def default(cls) -> "SignalConstraints":
        return cls()


# ─── Optimizer ────────────────────────────────────────────────────────────────

class HeuristicOptimizer:
    """
    Weighted adaptive heuristic signal optimizer.

    Algorithm:
        1. Compute a priority score for each phase (NS and EW).
        2. Select the phase with the higher score.
        3. Compute green duration proportional to the score ratio.
        4. Enforce min/max green constraints.
        5. Generate a natural-language explanation.

    Priority score formula:
        score = w_queue    * queue_norm
              + w_waiting  * waiting_norm
              + w_density  * density_norm
              + w_predict  * predicted_congestion_norm

    All inputs normalized to [0, 1] before weighting.
    """

    WEIGHTS = {
        "queue":   0.35,
        "waiting": 0.30,
        "density": 0.20,
        "predict": 0.15,
    }

    MAX_QUEUE = 50.0       # vehicles — normalization denominator
    MAX_WAITING = 300.0    # seconds
    MAX_DENSITY = 120.0    # veh/km
    MAX_CONGESTION = 100.0 # score units

    def __init__(
        self,
        constraints: Optional[SignalConstraints] = None,
        weights: Optional[dict] = None,
    ):
        self.constraints = constraints or SignalConstraints.default()
        if weights:
            self.WEIGHTS = weights

    # ── Core scoring ──────────────────────────────────────────────

    def _score_direction(self, d: DirectionState) -> float:
        """Compute priority score for a single direction [0, 1]."""
        q_norm = min(d.queue_length / self.MAX_QUEUE, 1.0)
        w_norm = min(d.waiting_time_sec / self.MAX_WAITING, 1.0)
        rho_norm = min(d.density_veh_km / self.MAX_DENSITY, 1.0)
        p_norm = min(d.predicted_score_5min / self.MAX_CONGESTION, 1.0)

        return (
            self.WEIGHTS["queue"]   * q_norm
            + self.WEIGHTS["waiting"] * w_norm
            + self.WEIGHTS["density"] * rho_norm
            + self.WEIGHTS["predict"] * p_norm
        )

    def _phase_score(self, state: TrafficState, phase: str) -> float:
        """Compute aggregate score for a phase (sum of its direction scores)."""
        if phase == "NS":
            return self._score_direction(state.north) + self._score_direction(state.south)
        else:
            return self._score_direction(state.east) + self._score_direction(state.west)

    # ── Green duration ────────────────────────────────────────────

    def _compute_green_duration(
        self, winning_score: float, total_score: float
    ) -> float:
        """
        Green duration proportional to the phase's share of total score,
        clamped to [min_green, max_green].
        """
        if total_score < 1e-6:
            # No traffic — use minimum green
            return self.constraints.min_green_sec

        ratio = winning_score / total_score
        # Map ratio [0.5, 1.0] → [min_green, max_green]
        # ratio < 0.5 means nearly equal pressure → near-default duration
        duration = self.constraints.min_green_sec + (
            ratio * (self.constraints.max_green_sec - self.constraints.min_green_sec)
        )
        return max(
            self.constraints.min_green_sec,
            min(self.constraints.max_green_sec, duration),
        )

    # ── Main interface ────────────────────────────────────────────

    def optimize(
        self,
        state: TrafficState,
        current_phase: str,
        elapsed_green_sec: float,
    ) -> SignalDecision:
        """
        Compute the optimal signal decision.

        Args:
            state: Current intersection traffic state.
            current_phase: Currently active phase ("NS" or "EW").
            elapsed_green_sec: How long the current phase has been green.

        Returns:
            SignalDecision with recommended phase, duration, and explanation.
        """
        ns_score = self._phase_score(state, "NS")
        ew_score = self._phase_score(state, "EW")
        total_score = ns_score + ew_score

        # Determine winning phase
        recommended_phase = "NS" if ns_score >= ew_score else "EW"
        winning_score = ns_score if recommended_phase == "NS" else ew_score

        # Safety constraint: do not switch before min_green elapsed
        if recommended_phase != current_phase:
            if elapsed_green_sec < self.constraints.min_green_sec:
                # Force-keep current phase
                recommended_phase = current_phase
                winning_score = ns_score if current_phase == "NS" else ew_score
        elif elapsed_green_sec >= self.constraints.max_green_sec:
            # The other direction must get a turn after max_green
            recommended_phase = "EW" if current_phase == "NS" else "NS"
            winning_score = ns_score if recommended_phase == "NS" else ew_score

        switched = recommended_phase != current_phase
        green_duration = self._compute_green_duration(winning_score, total_score)

        # Estimate queue reduction
        if recommended_phase == "NS":
            clearing_rate = 0.4  # vehicles/second through green
            queue_to_clear = state.north.queue_length + state.south.queue_length
        else:
            clearing_rate = 0.4
            queue_to_clear = state.east.queue_length + state.west.queue_length
        expected_reduction = min(queue_to_clear, clearing_rate * green_duration)

        next_phase = "EW" if recommended_phase == "NS" else "NS"

        reason = self._generate_reason(
            state, recommended_phase, current_phase, switched,
            green_duration, ns_score, ew_score
        )

        return SignalDecision(
            sim_time=state.sim_time,
            current_phase=current_phase,
            recommended_phase=recommended_phase,
            recommended_green_sec=green_duration,
            next_phase=next_phase,
            reason=reason,
            expected_queue_reduction=expected_reduction,
            switched=switched,
            ns_priority_score=ns_score,
            ew_priority_score=ew_score,
        )

    # ── Explanation generation ────────────────────────────────────

    def _generate_reason(
        self,
        state: TrafficState,
        recommended: str,
        current: str,
        switched: bool,
        duration: float,
        ns_score: float,
        ew_score: float,
    ) -> str:
        if recommended == "NS":
            dom_q = state.north.queue_length + state.south.queue_length
            dom_pred = max(state.north.predicted_score_5min, state.south.predicted_score_5min)
            direction_str = "North/South"
        else:
            dom_q = state.east.queue_length + state.west.queue_length
            dom_pred = max(state.east.predicted_score_5min, state.west.predicted_score_5min)
            direction_str = "East/West"

        forecast = f", 5-minute forecast: {self._score_to_level(dom_pred)} ({dom_pred:.0f}/100)" if dom_pred else ""

        if switched:
            action = f"Switched to {recommended} phase"
        else:
            action = f"Maintained {recommended} phase"

        return (
            f"{action}. {direction_str} queue: {dom_q:.0f} vehicles{forecast}. "
            f"NS priority={ns_score:.3f}, EW priority={ew_score:.3f}. "
            f"Recommended green: {duration:.0f}s "
            f"(min={self.constraints.min_green_sec:.0f}s, max={self.constraints.max_green_sec:.0f}s)."
        )

    @staticmethod
    def _score_to_level(score: float) -> str:
        if score <= 25:
            return "LOW"
        elif score <= 50:
            return "MODERATE"
        elif score <= 75:
            return "HIGH"
        return "SEVERE"
