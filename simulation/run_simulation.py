"""
Run one SUMO simulation and print the measured results.

    python simulation/run_simulation.py --scenario north_heavy --controller adaptive --seed 42
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.controllers.adaptive_controller import AdaptiveController
from simulation.controllers.fixed_time_controller import FixedTimeController
from simulation.controllers.metrics_collector import RunMetrics, summarise

SCENARIOS = ["low", "balanced", "north_heavy", "east_heavy", "peak_hour", "surge", "uneven"]
CONTROLLERS = ["fixed", "fixed_tuned", "adaptive", "adaptive_ml"]
TUNED_GREEN_SEC = 10  # best of 10, 15, 20, 25, 30 and 45s, chosen with seed 7
APPROACHES = ["north_in", "south_in", "east_in", "west_in"]
DEMAND_SEC = 3600   # vehicles enter during the first hour
LIMIT_SEC = 7200    # then the run continues until the roads are empty


def make_controller(name: str):
    if name == "fixed":
        return FixedTimeController()
    if name == "fixed_tuned":
        return FixedTimeController(green_sec=TUNED_GREEN_SEC)
    return AdaptiveController(use_ml=name == "adaptive_ml")


def find_sumo(gui: bool) -> str:
    name = "sumo-gui" if gui else "sumo"
    beside_python = Path(sys.executable).parent / name
    binary = shutil.which(name) or shutil.which(str(beside_python))
    if not binary:
        raise SystemExit("SUMO was not found. Install it with: pip install -r simulation/requirements.txt")
    return binary


def run(scenario: str, controller: str, seed: int, gui: bool = False, on_step=None) -> RunMetrics:
    """Run a scenario to the end. on_step(traci, controller, time) is called every simulated second."""
    import traci

    with tempfile.TemporaryDirectory() as folder:
        tripinfo = Path(folder) / "tripinfo.xml"
        traci.start([
            find_sumo(gui),
            "--net-file", str(ROOT / "simulation/networks/crossroads.net.xml"),
            "--route-files", str(ROOT / f"simulation/routes/{scenario}.rou.xml"),
            "--tripinfo-output", str(tripinfo),
            "--seed", str(seed),
            "--random-depart-offset", "30",  # each seed gives different arrival times
            "--time-to-teleport", "300",
            "--no-step-log", "--no-warnings",
        ])
        queues, teleports = [], 0
        try:
            signal = make_controller(controller)
            signal.initialize(traci)
            time = 0
            while time < LIMIT_SEC and traci.simulation.getMinExpectedNumber() > 0:
                traci.simulationStep()
                time += 1
                signal.step(traci, time)
                teleports += traci.simulation.getStartingTeleportNumber()
                if time <= DEMAND_SEC:
                    queues.append(sum(traci.edge.getLastStepHaltingNumber(e) for e in APPROACHES))
                if on_step:
                    on_step(traci, signal, time)
        finally:
            traci.close()
        return summarise(tripinfo, queues, teleports, scenario, controller, seed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one SUMO simulation")
    parser.add_argument("--scenario", choices=SCENARIOS, default="balanced")
    parser.add_argument("--controller", choices=CONTROLLERS, default="fixed")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--gui", action="store_true", help="Watch it in sumo-gui")
    args = parser.parse_args()
    print(json.dumps(run(args.scenario, args.controller, args.seed, args.gui).to_dict(), indent=2))


if __name__ == "__main__":
    main()
