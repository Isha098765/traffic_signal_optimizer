"""
simulation/controllers/adaptive_controller.py

TraCI-based Adaptive Signal Controller.
Reads live SUMO / simulation traffic states, computes rolling features, queries ML predictor,
invokes the Heuristic / GA signal optimizer, and commands the traffic light.
"""

from __future__ import annotations
import sys
from pathlib import Path
from typing import Optional, Dict

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.features.extractor import FeatureExtractor
from ml.prediction.predictor import CongestionPredictor
from ml.optimization.heuristic_optimizer import HeuristicOptimizer, TrafficState, SignalDecision


class AdaptiveController:
    """AI Adaptive Signal Controller connecting TraCI with perception & ML optimizer."""

    def __init__(self, tl_id: str = "center"):
        self.tl_id = tl_id
        self.extractor = FeatureExtractor()
        self.predictor = CongestionPredictor(models_dir=ROOT / "experiments" / "results" / "models")
        self.optimizer = HeuristicOptimizer()
        self.current_phase = "NS"
        self.elapsed_green_sec = 0.0
        self.last_switch_time = 0.0
        self.history: list[dict] = []

    def initialize(self, traci_module):
        """Set up initial SUMO traffic light program."""
        try:
            traci_module.trafficlight.setPhase(self.tl_id, 0)  # Phase 0 = NS Green
        except Exception as e:
            print(f"[AdaptiveController] Warning setting initial phase: {e}")

    def step(self, traci_module, sim_time: float) -> SignalDecision:
        """
        Simulation step handler called at every timestep (1 sec).
        """
        self.elapsed_green_sec += 1.0

        # 1. Read traffic state from SUMO TraCI
        state: TrafficState = self.extractor.update_from_sumo(traci_module, sim_time)

        # 2. Add ML Congestion Predictions
        state = self.predictor.predict(state)

        # 3. Optimize signal phase and duration
        decision: SignalDecision = self.optimizer.optimize(
            state=state,
            current_phase=self.current_phase,
            elapsed_green_sec=self.elapsed_green_sec,
        )

        # 4. Apply recommendation to SUMO traffic light
        if decision.switched:
            self.current_phase = decision.recommended_phase
            self.elapsed_green_sec = 0.0
            self.last_switch_time = sim_time

            # Map phase to SUMO phase index (0=NS Green, 3=EW Green)
            sumo_phase_idx = 0 if decision.recommended_phase == "NS" else 3
            try:
                traci_module.trafficlight.setPhase(self.tl_id, sumo_phase_idx)
                traci_module.trafficlight.setPhaseDuration(self.tl_id, decision.recommended_green_sec)
            except Exception:
                pass

        self.history.append(decision.to_dict())
        return decision
