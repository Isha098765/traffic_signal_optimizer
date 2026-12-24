"""
Record one adaptive SUMO run for the dashboard to replay.

    python scripts/record_replay.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.features.congestion import CongestionEstimator
from ml.features.extractor import FeatureExtractor
from simulation.run_simulation import run

SCENARIO, SEED, START_SEC, LENGTH_SEC = "north_heavy", 1, 300, 900
OUTPUT = ROOT / "experiments" / "results" / "replay.json"

frames = []
extractor, estimator = FeatureExtractor(), CongestionEstimator()


def record(traci, controller, time):
    if not START_SEC < time <= START_SEC + LENGTH_SEC or controller.last_decision is None:
        return
    state = extractor.update_from_sumo(traci, time)
    directions = {}
    for name in ("NORTH", "SOUTH", "EAST", "WEST"):
        d = state.get(name)
        directions[name] = {
            "direction": name,
            "vehicle_count": d.vehicle_count,
            "queue_length": d.queue_length,
            "average_speed_kmh": round(d.average_speed_kmh, 1),
            "occupancy": round(d.occupancy, 3),
            "density_veh_km": round(d.density_veh_km, 1),
            "waiting_time_sec": d.waiting_time_sec,
            "congestion_score": round(estimator.score_direction(d), 1),
        }
    frames.append({
        "sim_time": time,
        "current_phase": controller.current_phase,
        "active_green_sec": controller.elapsed_green_sec,
        "directions": directions,
        "decision": controller.last_decision.to_dict(),
    })


run(SCENARIO, "adaptive", SEED, on_step=record)
OUTPUT.write_text(json.dumps({"scenario": SCENARIO, "seed": SEED, "frames": frames}, separators=(",", ":")))
print(f"Saved {len(frames)} seconds to {OUTPUT.relative_to(ROOT)}")
