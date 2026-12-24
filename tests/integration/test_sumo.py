"""These tests run SUMO. They take a few seconds each."""

import pytest

pytest.importorskip("traci")

from simulation.run_simulation import run


def record_signals(controller):
    signals = []
    metrics = run("north_heavy", controller, 3,
                  on_step=lambda traci, _, time: signals.append(traci.trafficlight.getPhase("center")))
    return metrics, signals


@pytest.mark.parametrize("controller", ["fixed", "adaptive"])
def test_green_is_always_followed_by_yellow_and_all_red(controller):
    metrics, signals = record_signals(controller)
    stages = [p for i, p in enumerate(signals) if i == 0 or p != signals[i - 1]]
    assert len(stages) > 10
    assert all(after == (before + 1) % 6 for before, after in zip(stages, stages[1:]))
    assert metrics.vehicles_completed > 800 and metrics.teleports == 0


def test_same_seed_gives_the_same_result():
    assert run("low", "adaptive", 5) == run("low", "adaptive", 5)


def test_adaptive_waits_less_than_the_45_second_timer():
    fixed, adaptive = run("north_heavy", "fixed", 3), run("north_heavy", "adaptive", 3)
    assert adaptive.vehicles_completed == fixed.vehicles_completed
    assert adaptive.avg_waiting_time_sec < fixed.avg_waiting_time_sec
