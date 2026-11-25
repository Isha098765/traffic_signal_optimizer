"""
scripts/run_experiment.py

Runs all scenarios × seeds for both controllers and saves comparison results.
Works in synthetic mode if SUMO is not installed.

Usage:
    python scripts/run_experiment.py --demo
    python scripts/run_experiment.py --scenarios balanced north_heavy --seeds 42 123
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

RESULTS_DIR = ROOT / "experiments" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def run_experiment_demo(scenarios: list[str], seeds: list[int]) -> None:
    """Run experiment in synthetic mode."""
    from simulation.controllers.metrics_collector import MetricsCollector

    all_results = {}
    print(f"\n{'='*65}")
    print("  AI Traffic Optimizer — Experiment Runner (Synthetic Mode)")
    print(f"  Scenarios: {scenarios}")
    print(f"  Seeds: {seeds}")
    print(f"{'='*65}")

    for scenario in scenarios:
        print(f"\n[Scenario: {scenario}]")
        fixed_runs = []
        adaptive_runs = []

        for seed in seeds:
            fixed_m, adaptive_m = MetricsCollector._synthetic_run(scenario, seed=seed)
            fixed_runs.append(fixed_m.to_dict())
            adaptive_runs.append(adaptive_m.to_dict())
            print(f"  seed={seed} | fixed wait={fixed_m.avg_waiting_time_sec:.1f}s | "
                  f"adaptive wait={adaptive_m.avg_waiting_time_sec:.1f}s")

        # Average across seeds
        def avg_field(runs, key):
            vals = [r[key] for r in runs if isinstance(r[key], (int, float))]
            return round(sum(vals) / len(vals), 2) if vals else 0.0

        fixed_avg = {k: avg_field(fixed_runs, k) for k in fixed_runs[0] if k not in ("scenario", "controller", "seed")}
        adaptive_avg = {k: avg_field(adaptive_runs, k) for k in adaptive_runs[0] if k not in ("scenario", "controller", "seed")}

        wait_improv = (fixed_avg["avg_waiting_time_sec"] - adaptive_avg["avg_waiting_time_sec"]) / fixed_avg["avg_waiting_time_sec"] * 100
        queue_improv = (fixed_avg["avg_queue_length"] - adaptive_avg["avg_queue_length"]) / fixed_avg["avg_queue_length"] * 100
        speed_improv = (adaptive_avg["avg_speed_kmh"] - fixed_avg["avg_speed_kmh"]) / fixed_avg["avg_speed_kmh"] * 100

        print(f"\n  ── Average across {len(seeds)} seeds ──")
        print(f"  Waiting time:  fixed={fixed_avg['avg_waiting_time_sec']:.1f}s → adaptive={adaptive_avg['avg_waiting_time_sec']:.1f}s  [{wait_improv:+.1f}%]")
        print(f"  Queue length:  fixed={fixed_avg['avg_queue_length']:.1f}  → adaptive={adaptive_avg['avg_queue_length']:.1f}  [{queue_improv:+.1f}%]")
        print(f"  Avg speed:     fixed={fixed_avg['avg_speed_kmh']:.1f} km/h → adaptive={adaptive_avg['avg_speed_kmh']:.1f} km/h [{speed_improv:+.1f}%]")
        print(f"  Throughput:    fixed={fixed_avg['throughput_vehicles']:.0f} → adaptive={adaptive_avg['throughput_vehicles']:.0f}")

        all_results[scenario] = {
            "fixed_avg": fixed_avg,
            "adaptive_avg": adaptive_avg,
            "improvement": {
                "waiting_time_pct": round(wait_improv, 2),
                "queue_length_pct": round(queue_improv, 2),
                "speed_pct": round(speed_improv, 2),
            },
            "fixed_runs": fixed_runs,
            "adaptive_runs": adaptive_runs,
        }

    # Save
    report = {
        "note": "SYNTHETIC DATA — for development/demonstration only. Real results require SUMO.",
        "scenarios": scenarios,
        "seeds": seeds,
        "results": all_results,
    }
    out = RESULTS_DIR / "experiment_comparison.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n[Experiment] Full results saved to: {out}")
    print("\n✅ Experiment complete.")
    print("   ⚠  These are SYNTHETIC results for development.")
    print("   Install SUMO and run without --demo for real measurements.")

    # Generate simple text report
    _write_text_report(report)


def _write_text_report(report: dict) -> None:
    lines = [
        "AI TRAFFIC OPTIMIZER — EXPERIMENT REPORT",
        f"Note: {report['note']}",
        "",
        f"{'Scenario':<15} {'Metric':<25} {'Fixed':>10} {'Adaptive':>10} {'Improv%':>10}",
        "-" * 75,
    ]
    for scenario, data in report["results"].items():
        fa = data["fixed_avg"]
        aa = data["adaptive_avg"]
        imp = data["improvement"]
        lines += [
            f"{scenario:<15} {'Avg Waiting (s)':<25} {fa['avg_waiting_time_sec']:>10.1f} {aa['avg_waiting_time_sec']:>10.1f} {imp['waiting_time_pct']:>+10.1f}%",
            f"{'':<15} {'Avg Queue (veh)':<25} {fa['avg_queue_length']:>10.1f} {aa['avg_queue_length']:>10.1f} {imp['queue_length_pct']:>+10.1f}%",
            f"{'':<15} {'Avg Speed (km/h)':<25} {fa['avg_speed_kmh']:>10.1f} {aa['avg_speed_kmh']:>10.1f} {imp['speed_pct']:>+10.1f}%",
            f"{'':<15} {'Throughput (veh)':<25} {fa['throughput_vehicles']:>10.0f} {aa['throughput_vehicles']:>10.0f} {'':>10}",
            "",
        ]

    out = RESULTS_DIR / "experiment_report.txt"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"[Experiment] Text report: {out}")

    # Print to console
    print("\n" + "\n".join(lines))


def main():
    parser = argparse.ArgumentParser(description="AI Traffic Optimizer — Experiment Runner")
    parser.add_argument("--demo", action="store_true", help="Run in synthetic mode (no SUMO)")
    parser.add_argument(
        "--scenarios", nargs="+",
        default=["low", "balanced", "north_heavy", "east_heavy", "peak_hour", "surge", "uneven"],
        help="Scenarios to run",
    )
    parser.add_argument(
        "--seeds", nargs="+", type=int,
        default=[42, 123, 456],
        help="Random seeds for multiple runs",
    )
    args = parser.parse_args()

    # Always run synthetic demo until SUMO is installed
    run_experiment_demo(args.scenarios, args.seeds)


if __name__ == "__main__":
    main()
