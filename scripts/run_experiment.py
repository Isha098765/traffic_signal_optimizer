"""
Run every scenario with every controller in SUMO and save the measured results.

    python scripts/run_experiment.py

Writes experiments/results/benchmark.json, which the README, API and dashboard use.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from simulation.run_simulation import CONTROLLERS, SCENARIOS, run

OUTPUT = ROOT / "experiments" / "results" / "benchmark.json"


def run_one(job: tuple[str, str, int]) -> dict:
    return run(*job).to_dict()


def average(runs: list[dict]) -> dict:
    result = {
        key: round(statistics.mean(r[key] for r in runs), 2)
        for key in runs[0] if key not in ("scenario", "controller", "seed")
    }
    result["waiting_time_stdev"] = round(statistics.stdev(r["avg_waiting_time_sec"] for r in runs), 2)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3, 4, 5])
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    if len(args.seeds) < 2:
        parser.error("Use at least two seeds")

    jobs = list(product(SCENARIOS, CONTROLLERS, args.seeds))
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(run_one, jobs))

    grouped = defaultdict(list)
    for r in runs:
        grouped[r["scenario"], r["controller"]].append(r)
    results = {s: {c: average(grouped[s, c]) for c in CONTROLLERS} for s in SCENARIOS}
    OUTPUT.write_text(json.dumps(
        {"source": "SUMO simulation", "seeds": args.seeds, "results": results, "runs": runs}, indent=1) + "\n")

    print(f"{'Average wait (s)':<18}" + "".join(f"{c:>14}" for c in CONTROLLERS))
    for s in SCENARIOS:
        print(f"{s:<18}" + "".join(f"{results[s][c]['avg_waiting_time_sec']:>14}" for c in CONTROLLERS))
    print(f"Saved {len(runs)} runs to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
