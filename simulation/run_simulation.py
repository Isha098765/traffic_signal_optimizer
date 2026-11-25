"""
simulation/run_simulation.py

Main simulation runner.

Usage:
    # With SUMO installed:
    python simulation/run_simulation.py --controller fixed --scenario balanced --seed 42

    # Without SUMO (synthetic demo):
    python simulation/run_simulation.py --demo

    # Show help:
    python simulation/run_simulation.py --help
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

RESULTS_DIR = ROOT / "experiments" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


VALID_SCENARIOS = ["low", "balanced", "north_heavy", "east_heavy", "peak_hour", "surge", "uneven"]
VALID_CONTROLLERS = ["fixed", "adaptive"]


def check_sumo() -> tuple[bool, str]:
    """Check if SUMO is installed and SUMO_HOME is set."""
    sumo_home = os.environ.get("SUMO_HOME", "")
    if not sumo_home:
        # Try common Windows paths
        for p in ["C:/Program Files/Eclipse/Sumo", "C:/sumo"]:
            if Path(p).exists():
                os.environ["SUMO_HOME"] = p
                sumo_home = p
                break

    if not sumo_home:
        return False, "SUMO_HOME not set"

    sumo_bin = Path(sumo_home) / "bin" / "sumo.exe"
    if not sumo_bin.exists():
        sumo_bin = Path(sumo_home) / "bin" / "sumo"
    if not sumo_bin.exists():
        return False, f"sumo binary not found in {sumo_home}/bin/"

    # Try importing traci
    tools_path = Path(sumo_home) / "tools"
    if str(tools_path) not in sys.path:
        sys.path.insert(0, str(tools_path))
    try:
        import traci  # noqa: F401
        return True, sumo_home
    except ImportError:
        return False, "TraCI module not importable (add SUMO tools to PYTHONPATH)"


def run_with_sumo(
    scenario: str,
    controller: str,
    seed: int,
    duration_sec: int,
    gui: bool = False,
) -> dict:
    """Run simulation using SUMO + TraCI."""
    sumo_available, msg = check_sumo()
    if not sumo_available:
        raise RuntimeError(f"SUMO not available: {msg}")

    import traci

    from simulation.controllers.fixed_time_controller import FixedTimeController
    from simulation.controllers.metrics_collector import MetricsCollector

    sumo_home = os.environ["SUMO_HOME"]
    tools = Path(sumo_home) / "tools"
    if str(tools) not in sys.path:
        sys.path.insert(0, str(tools))

    cfg_file = ROOT / "simulation" / "configs" / f"{scenario}_{controller}.sumocfg"
    if not cfg_file.exists():
        raise FileNotFoundError(
            f"Config not found: {cfg_file}\n"
            "Run: python scripts/generate_network.py  first."
        )

    net_file = ROOT / "simulation" / "networks" / "crossroads.net.xml"
    if not net_file.exists():
        raise FileNotFoundError(
            f"Network not found: {net_file}\n"
            "Run: python scripts/generate_network.py and then netgenerate."
        )

    sumo_binary = "sumo-gui" if gui else "sumo"
    sumo_cmd = [
        sumo_binary,
        "-c", str(cfg_file),
        "--seed", str(seed),
        "--no-warnings",
        "--time-to-teleport", "300",
    ]

    print(f"[Simulation] Starting SUMO: {scenario} / {controller} / seed={seed}")
    traci.start(sumo_cmd)

    collector = MetricsCollector(scenario, controller, seed, RESULTS_DIR)
    collector.start(traci)

    if controller == "fixed":
        ctrl = FixedTimeController()
        ctrl.initialize(traci)

    elif controller == "adaptive":
        from simulation.controllers.adaptive_controller import AdaptiveController
        ctrl = AdaptiveController()
        ctrl.initialize(traci)

    step = 0
    while traci.simulation.getMinExpectedNumber() > 0 and step < duration_sec:
        traci.simulationStep()
        sim_time = traci.simulation.getTime()
        collector.step(traci, sim_time)

        if controller == "adaptive":
            ctrl.step(traci, sim_time)

        step += 1

    metrics = collector.finalize(traci)
    traci.close()

    print(metrics.summary_str())
    return metrics.to_dict()


def run_demo() -> None:
    """Run synthetic demo when SUMO is not available."""
    from simulation.controllers.metrics_collector import MetricsCollector
    from simulation.controllers.fixed_time_controller import FixedTimeController

    print("\n" + "=" * 60)
    print("  AI Traffic Optimizer — Phase 1 Demo")
    print("  (Synthetic mode — SUMO not required)")
    print("=" * 60)

    # Show fixed-time controller demo
    print("\n[1/3] Fixed-Time Controller Logic:")
    ctrl = FixedTimeController()
    ctrl.run_demo(duration_sec=200)

    # Show optimizer demo
    print("\n[2/3] Heuristic Optimizer Demo:")
    from ml.optimization.heuristic_optimizer import (
        HeuristicOptimizer, TrafficState, DirectionState
    )
    optimizer = HeuristicOptimizer()

    # Simulate a traffic surge from North
    states = [
        # Normal balanced state
        TrafficState(
            sim_time=0,
            north=DirectionState("NORTH", vehicle_count=10, queue_length=5, average_speed_kmh=30, density_veh_km=20),
            south=DirectionState("SOUTH", vehicle_count=8,  queue_length=3, average_speed_kmh=35, density_veh_km=15),
            east=DirectionState("EAST",  vehicle_count=9,  queue_length=4, average_speed_kmh=32, density_veh_km=18),
            west=DirectionState("WEST",  vehicle_count=7,  queue_length=3, average_speed_kmh=36, density_veh_km=14),
        ),
        # North surge
        TrafficState(
            sim_time=300,
            north=DirectionState("NORTH", vehicle_count=42, queue_length=28, average_speed_kmh=10,
                                 density_veh_km=80, waiting_time_sec=95, predicted_score_5min=82),
            south=DirectionState("SOUTH", vehicle_count=10, queue_length=4, average_speed_kmh=30, density_veh_km=18),
            east=DirectionState("EAST",  vehicle_count=11, queue_length=5, average_speed_kmh=28, density_veh_km=20),
            west=DirectionState("WEST",  vehicle_count=9,  queue_length=3, average_speed_kmh=32, density_veh_km=15),
        ),
    ]

    labels = ["t=0s (balanced)", "t=300s (North surge)"]
    print(f"\n{'Time':<20} {'Phase':>6} {'Green':>8} {'NS-score':>10} {'EW-score':>10}")
    print("-" * 60)

    current_phase = "NS"
    for state, label in zip(states, labels):
        decision = optimizer.optimize(state, current_phase, elapsed_green_sec=20)
        print(f"{label:<20} {decision.recommended_phase:>6} {decision.recommended_green_sec:>7.0f}s "
              f"{decision.ns_priority_score:>10.3f} {decision.ew_priority_score:>10.3f}")
        print(f"  |-- Reason: {decision.reason[:90]}...")
        current_phase = decision.recommended_phase

    # Show metrics comparison
    print("\n[3/3] Performance Metrics (Synthetic Illustrative Results):")
    fixed_m, adaptive_m = MetricsCollector.run_demo()

    # Save results
    comparison = {
        "note": "SYNTHETIC DATA — for development/demonstration only",
        "scenario": "north_heavy",
        "fixed": fixed_m.to_dict(),
        "adaptive": adaptive_m.to_dict(),
        "improvement": {
            "waiting_time_pct": round(
                (fixed_m.avg_waiting_time_sec - adaptive_m.avg_waiting_time_sec)
                / fixed_m.avg_waiting_time_sec * 100, 1
            ),
            "queue_length_pct": round(
                (fixed_m.avg_queue_length - adaptive_m.avg_queue_length)
                / fixed_m.avg_queue_length * 100, 1
            ),
        },
    }

    out = RESULTS_DIR / "demo_comparison.json"
    out.write_text(json.dumps(comparison, indent=2), encoding="utf-8")
    print(f"\n[Demo] Results saved to: {out}")
    print("\n[OK] Phase 1 demo complete! All core components are functional.")
    print("   Next step: Install SUMO to run real traffic simulations.")
    print("   SUMO download: https://sumo.dlr.de/docs/Downloads.php")


def main():
    parser = argparse.ArgumentParser(
        description="AI Traffic Optimizer — Simulation Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Synthetic demo (no SUMO required):
  python simulation/run_simulation.py --demo

  # With SUMO installed:
  python simulation/run_simulation.py --controller fixed --scenario balanced --seed 42
  python simulation/run_simulation.py --controller adaptive --scenario north_heavy --seed 42 --gui
        """,
    )
    parser.add_argument("--demo", action="store_true", help="Run synthetic demo (no SUMO)")
    parser.add_argument("--controller", choices=VALID_CONTROLLERS, default="fixed")
    parser.add_argument("--scenario",   choices=VALID_SCENARIOS,   default="balanced")
    parser.add_argument("--seed",       type=int, default=42)
    parser.add_argument("--duration",   type=int, default=3600, help="Simulation duration (seconds)")
    parser.add_argument("--gui",        action="store_true", help="Use sumo-gui instead of sumo")

    args = parser.parse_args()

    if args.demo:
        run_demo()
        return

    # Check SUMO
    sumo_ok, msg = check_sumo()
    if not sumo_ok:
        print(f"[WARNING] SUMO not available: {msg}")
        print("[INFO] Falling back to synthetic demo mode...")
        print("[INFO] Install SUMO from: https://sumo.dlr.de/docs/Downloads.php")
        run_demo()
        return

    metrics = run_with_sumo(
        scenario=args.scenario,
        controller=args.controller,
        seed=args.seed,
        duration_sec=args.duration,
        gui=args.gui,
    )
    print(f"\nResults saved to: {RESULTS_DIR}")


if __name__ == "__main__":
    main()
