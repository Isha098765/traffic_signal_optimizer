"""
ml/prediction/synthetic_data.py

Synthetic time-series traffic observation generator.
Generates realistic traffic features over time under diverse urban demand profiles
(morning peak, surge, evening rush, quiet period, uneven flows).
"""

from __future__ import annotations
import numpy as np
import pandas as pd
from pathlib import Path


def generate_traffic_dataset(num_samples: int = 2400, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic time-series traffic observation DataFrame.

    Columns:
        timestamp_sec, direction, vehicle_count, queue_length, average_speed_kmh,
        occupancy, density_veh_km, waiting_time_sec, congestion_score_current,
        target_congestion_5min, target_congestion_10min, target_congestion_15min
    """
    np.random.seed(seed)
    records = []

    directions = ["NORTH", "SOUTH", "EAST", "WEST"]
    total_steps = num_samples // len(directions)

    for i in range(total_steps):
        sim_time = i * 30.0  # 30-second steps (covers 20 hours of traffic)

        # Diurnal pattern (peak morning t=300-600, evening peak t=1200-1500)
        time_of_day_norm = (sim_time % 86400) / 86400.0
        peak1 = np.exp(-((time_of_day_norm - 0.3) ** 2) / 0.005)
        peak2 = np.exp(-((time_of_day_norm - 0.7) ** 2) / 0.005)
        surge = 1.0 + 1.8 * (peak1 + peak2)

        for direction in directions:
            # Directional bias (e.g. North morning surge, East evening surge)
            dir_mult = 1.0
            if direction == "NORTH" and peak1 > 0.4:
                dir_mult = 1.8
            elif direction == "EAST" and peak2 > 0.4:
                dir_mult = 1.6

            base_count = float(np.random.poisson(12 * surge * dir_mult))
            queue_len = float(np.random.poisson(max(0, (base_count - 5) * 1.5)))
            avg_speed = max(5.0, min(55.0, 50.0 - (queue_len * 1.3) + np.random.normal(0, 3)))
            density = min(120.0, queue_len * 2.2 + base_count * 1.1)
            occupancy = min(1.0, density / 120.0)
            waiting_time = queue_len * np.random.uniform(8.0, 15.0)

            # Formula score
            curr_score = min(100.0, (density/120.0 * 30.0 + queue_len/50.0 * 30.0 + (1 - avg_speed/60.0) * 25.0 + occupancy * 15.0))

            records.append({
                "step": i,
                "timestamp_sec": sim_time,
                "direction": direction,
                "vehicle_count": base_count,
                "queue_length": queue_len,
                "average_speed_kmh": avg_speed,
                "occupancy": occupancy,
                "density_veh_km": density,
                "waiting_time_sec": waiting_time,
                "congestion_score_current": curr_score,
            })

    df = pd.DataFrame(records)

    # Generate forward targets (+5min = +10 steps, +10min = +20 steps, +15min = +30 steps)
    df["target_congestion_5min"] = df.groupby("direction")["congestion_score_current"].shift(-10).fillna(df["congestion_score_current"])
    df["target_congestion_10min"] = df.groupby("direction")["congestion_score_current"].shift(-20).fillna(df["congestion_score_current"])
    df["target_congestion_15min"] = df.groupby("direction")["congestion_score_current"].shift(-30).fillna(df["congestion_score_current"])

    # Add small noise to targets
    for h in [5, 10, 15]:
        col = f"target_congestion_{h}min"
        df[col] = (df[col] + np.random.normal(0, 2.0, len(df))).clip(0, 100)

    return df


if __name__ == "__main__":
    out_dir = Path("datasets/processed")
    out_dir.mkdir(parents=True, exist_ok=True)
    df = generate_traffic_dataset(num_samples=3200)
    out_csv = out_dir / "synthetic_traffic_dataset.csv"
    df.to_csv(out_csv, index=False)
    print(f"[synthetic_data] Saved dataset with {len(df)} records to {out_csv}")
