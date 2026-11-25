"""
ml/optimization/rl_agent.py

Deep Q-Network / Q-Learning Reinforcement Learning agent skeleton for traffic signal timing.
"""

from __future__ import annotations
import random
from typing import Dict, List, Tuple
import numpy as np

from ml.optimization.heuristic_optimizer import TrafficState, SignalDecision


class RLAgent:
    """Q-Learning / Policy agent for adaptive signal phase selection."""

    def __init__(self, actions: List[str] = None):
        self.actions = actions or ["NS", "EW"]
        self.q_table: Dict[Tuple[int, int], np.ndarray] = {}
        self.gamma = 0.95
        self.epsilon = 0.1

    def _discretize_state(self, state: TrafficState) -> Tuple[int, int]:
        """Discretize continuous traffic queues into discrete grid states."""
        ns_q = int(min(state.north.queue_length + state.south.queue_length, 50) // 5)
        ew_q = int(min(state.east.queue_length + state.west.queue_length, 50) // 5)
        return (ns_q, ew_q)

    def select_action(self, state: TrafficState) -> str:
        s = self._discretize_state(state)
        if s not in self.q_table:
            self.q_table[s] = np.zeros(len(self.actions))

        if random.random() < self.epsilon:
            idx = random.randint(0, len(self.actions) - 1)
        else:
            idx = int(np.argmax(self.q_table[s]))
        return self.actions[idx]

    def update(self, state: TrafficState, action: str, reward: float, next_state: TrafficState):
        s = self._discretize_state(state)
        ns = self._discretize_state(next_state)
        a_idx = self.actions.index(action)

        if s not in self.q_table:
            self.q_table[s] = np.zeros(len(self.actions))
        if ns not in self.q_table:
            self.q_table[ns] = np.zeros(len(self.actions))

        best_next_a = np.max(self.q_table[ns])
        self.q_table[s][a_idx] += 0.1 * (reward + self.gamma * best_next_a - self.q_table[s][a_idx])
