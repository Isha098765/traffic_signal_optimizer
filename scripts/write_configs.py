"""
ml/configs/signal_constraints.yaml — written as Python dict then saved.
This module provides the SignalConstraints dataclass loaded from YAML.
"""

# Default signal constraints (written to YAML on first import if missing)
DEFAULT_CONSTRAINTS = {
    "signal_constraints": {
        "min_green_sec": 10,
        "max_green_sec": 90,
        "yellow_sec": 3,
        "all_red_sec": 2,
        "min_phase_duration_sec": 15,  # min_green + yellow + all_red
        "max_phase_switches_per_hour": 60,
        "switch_penalty_weight": 0.10,
    },
    "phases": {
        "NS": {
            "name": "North/South Green",
            "directions_green": ["NORTH", "SOUTH"],
            "directions_red": ["EAST", "WEST"],
            "sumo_phase_index": 0,
        },
        "EW": {
            "name": "East/West Green",
            "directions_green": ["EAST", "WEST"],
            "directions_red": ["NORTH", "SOUTH"],
            "sumo_phase_index": 3,
        },
    },
}

DEFAULT_CONGESTION = {
    "congestion": {
        "weights": {
            "density": 0.30,
            "queue": 0.30,
            "speed": 0.25,
            "occupancy": 0.15,
        },
        "thresholds": {
            "low": 25,
            "moderate": 50,
            "high": 75,
            "severe": 100,
        },
        "normalization": {
            "max_density_veh_km": 120.0,
            "max_queue_vehicles": 50.0,
            "max_speed_kmh": 60.0,
            "max_occupancy": 1.0,
        },
    }
}

DEFAULT_MODEL_CONFIG = {
    "model": {
        "type": "xgboost",
        "horizons_min": [5, 10, 15],
        "random_seed": 42,
        "xgboost": {
            "n_estimators": 500,
            "learning_rate": 0.05,
            "max_depth": 6,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "min_child_weight": 5,
            "reg_alpha": 0.1,
            "reg_lambda": 1.0,
        },
        "random_forest": {
            "n_estimators": 200,
            "max_depth": 15,
            "min_samples_leaf": 5,
            "n_jobs": -1,
        },
        "training": {
            "test_size": 0.15,
            "val_size": 0.15,
            "cv_splits": 5,
        },
    }
}


def write_defaults(ml_configs_dir):
    """Write default YAML config files if they don't exist."""
    import yaml
    from pathlib import Path

    configs = {
        "signal_constraints.yaml": DEFAULT_CONSTRAINTS,
        "congestion.yaml": DEFAULT_CONGESTION,
        "model_config.yaml": DEFAULT_MODEL_CONFIG,
    }

    ml_configs_dir = Path(ml_configs_dir)
    ml_configs_dir.mkdir(parents=True, exist_ok=True)

    for filename, data in configs.items():
        path = ml_configs_dir / filename
        if not path.exists():
            path.write_text(yaml.dump(data, default_flow_style=False), encoding="utf-8")
            print(f"  [OK] Created config: {path.name}")
        else:
            print(f"  [SKIP] Already exists: {path.name}")


if __name__ == "__main__":
    from pathlib import Path
    ml_configs_dir = Path(__file__).resolve().parent.parent / "ml" / "configs"
    print(f"Writing configs to: {ml_configs_dir}")
    write_defaults(ml_configs_dir)
    print("Done.")
