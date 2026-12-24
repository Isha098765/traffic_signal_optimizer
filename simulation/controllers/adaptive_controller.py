"""
Adaptive signal controller.

Every few seconds it reads the traffic state from SUMO and asks the heuristic optimizer
which direction should be green. A change always goes through yellow and all-red.
"""

from __future__ import annotations

from pathlib import Path

from ml.features.congestion import CongestionEstimator
from ml.features.extractor import FeatureExtractor
from ml.optimization.heuristic_optimizer import HeuristicOptimizer, SignalConstraints, SignalDecision

ROOT = Path(__file__).resolve().parent.parent.parent

# Phase numbers in crossroads.net.xml: 0 NS green, 1 yellow, 2 all-red, 3 EW green, 4 yellow, 5 all-red
GREEN_PHASE = {"NS": 0, "EW": 3}
HOLD_SEC = 100_000  # keep the green until the controller ends it


class AdaptiveController:
    def __init__(self, tl_id: str = "center", use_ml: bool = False, decision_interval_sec: int = 5):
        self.tl_id = tl_id
        self.interval = decision_interval_sec
        self.extractor = FeatureExtractor()
        self.estimator = CongestionEstimator()
        self.optimizer = HeuristicOptimizer(
            SignalConstraints.from_yaml(ROOT / "ml" / "configs" / "signal_constraints.yaml")
        )
        self.predictor = None
        if use_ml:
            from ml.prediction.predictor import CongestionPredictor
            self.predictor = CongestionPredictor(ROOT / "experiments" / "results" / "models")
        self.current_phase = "NS"
        self.elapsed_green_sec = 0
        self.state = None
        self.last_decision: SignalDecision | None = None

    def initialize(self, traci) -> None:
        traci.trafficlight.setPhase(self.tl_id, GREEN_PHASE["NS"])
        traci.trafficlight.setPhaseDuration(self.tl_id, HOLD_SEC)

    def step(self, traci, sim_time: float) -> None:
        if traci.trafficlight.getPhase(self.tl_id) != GREEN_PHASE[self.current_phase]:
            return  # yellow or all-red: SUMO moves on to the next green by itself

        if self.elapsed_green_sec == 0:
            traci.trafficlight.setPhaseDuration(self.tl_id, HOLD_SEC)
        self.elapsed_green_sec += 1
        if self.elapsed_green_sec % self.interval:
            return

        self.state = self.extractor.update_from_sumo(traci, sim_time)
        for direction in ("north", "south", "east", "west"):
            approach = getattr(self.state, direction)
            approach.congestion_score = self.estimator.score_direction(approach)
        if self.predictor:
            self.predictor.predict(self.state)

        self.last_decision = self.optimizer.optimize(self.state, self.current_phase, self.elapsed_green_sec)
        if self.last_decision.switched:
            yellow = GREEN_PHASE[self.current_phase] + 1
            traci.trafficlight.setPhase(self.tl_id, yellow)
            self.current_phase = self.last_decision.recommended_phase
            self.elapsed_green_sec = 0
