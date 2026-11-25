"""
ml/optimization/genetic_optimizer.py

Genetic Algorithm (GA) signal timing optimizer for multi-phase intersections.
Optimizes phase green split ratios to minimize aggregate queue delays.
"""

from __future__ import annotations
import random
from typing import List, Tuple
import numpy as np

from ml.optimization.heuristic_optimizer import TrafficState


class GeneticOptimizer:
    """GA population-based optimizer for signal timing search."""

    def __init__(
        self,
        population_size: int = 20,
        generations: int = 15,
        min_green: float = 10.0,
        max_green: float = 90.0,
    ):
        self.pop_size = population_size
        self.generations = generations
        self.min_green = min_green
        self.max_green = max_green

    def fitness(self, chromosome: List[float], state: TrafficState) -> float:
        """
        Evaluate candidate green durations [ns_green, ew_green].
        Fitness = - (total queue remaining after green split).
        """
        ns_green, ew_green = chromosome
        ns_q = state.north.queue_length + state.south.queue_length
        ew_q = state.east.queue_length + state.west.queue_length

        clearing_rate = 0.4  # veh/sec
        rem_ns = max(0.0, ns_q - clearing_rate * ns_green)
        rem_ew = max(0.0, ew_q - clearing_rate * ew_green)

        # Penalty for extreme cycle length (> 120s)
        cycle_penalty = max(0.0, (ns_green + ew_green) - 120.0) * 0.5
        return -(rem_ns + rem_ew + cycle_penalty)

    def optimize(self, state: TrafficState) -> Tuple[float, float, str]:
        """
        Run GA optimization loop.
        Returns: (best_ns_green, best_ew_green, reason_str)
        """
        # Generate initial population
        pop = [
            [
                random.uniform(self.min_green, self.max_green),
                random.uniform(self.min_green, self.max_green),
            ]
            for _ in range(self.pop_size)
        ]

        best_ind = pop[0]
        best_fit = -float("inf")

        for _ in range(self.generations):
            scores = [self.fitness(ind, state) for ind in pop]
            for ind, fit in zip(pop, scores):
                if fit > best_fit:
                    best_fit = fit
                    best_ind = ind

            # Selection (Tournament)
            selected = []
            for _ in range(self.pop_size):
                i1, i2 = random.sample(range(self.pop_size), 2)
                winner = pop[i1] if scores[i1] > scores[i2] else pop[i2]
                selected.append(winner.copy())

            # Crossover & Mutation
            next_pop = []
            for i in range(0, self.pop_size, 2):
                p1, p2 = selected[i], selected[(i + 1) % self.pop_size]
                c1, c2 = p1.copy(), p2.copy()
                if random.random() < 0.7:
                    alpha = random.random()
                    c1[0] = alpha * p1[0] + (1 - alpha) * p2[0]
                    c2[0] = (1 - alpha) * p1[0] + alpha * p2[0]

                # Mutate
                for c in [c1, c2]:
                    if random.random() < 0.3:
                        c[0] = max(self.min_green, min(self.max_green, c[0] + random.gauss(0, 5)))
                        c[1] = max(self.min_green, min(self.max_green, c[1] + random.gauss(0, 5)))
                next_pop.extend([c1, c2])
            pop = next_pop[:self.pop_size]

        ns_g, ew_g = round(best_ind[0], 1), round(best_ind[1], 1)
        reason = f"GA optimized split over {self.generations} gens: NS={ns_g}s, EW={ew_g}s (Score={best_fit:.1f})"
        return ns_g, ew_g, reason
