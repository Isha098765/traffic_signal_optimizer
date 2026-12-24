"""
Train the XGBoost models that forecast congestion 5, 10 and 15 minutes ahead.

    python ml/training/train.py

The data is synthetic (ml/prediction/synthetic_data.py) and covers five days. The models
learn from the first four days and are tested on the fifth.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sklearn.metrics import mean_absolute_error, r2_score
from xgboost import XGBRegressor

from ml.prediction.predictor import CongestionPredictor
from ml.prediction.synthetic_data import STEPS_PER_DAY, generate_traffic_dataset

MODELS_DIR = ROOT / "experiments" / "results" / "models"
FEATURES = CongestionPredictor.FEATURE_NAMES


def main() -> None:
    data = generate_traffic_dataset(days=5)
    split = 4 * STEPS_PER_DAY
    report = {}
    for minutes in (5, 10, 15):
        target = f"target_congestion_{minutes}min"
        gap = minutes * 2  # 30-second steps: keep training targets out of the test period
        train = data[data["step"] < split - gap]
        last = data["step"].max() - gap  # later rows have no real future value
        test = data[(data["step"] >= split) & (data["step"] <= last)]
        model = XGBRegressor(n_estimators=120, learning_rate=0.05, max_depth=3, random_state=42)
        model.fit(train[FEATURES].to_numpy(), train[target])
        predicted = model.predict(test[FEATURES].to_numpy())
        model.save_model(MODELS_DIR / f"xgboost_horizon_{minutes}min.json")
        report[f"horizon_{minutes}min"] = {
            "mae": round(float(mean_absolute_error(test[target], predicted)), 2),
            "r2_score": round(float(r2_score(test[target], predicted)), 3),
            "mae_if_nothing_changes": round(float(mean_absolute_error(test[target], test["congestion_score_current"])), 2),
            "num_train": len(train),
            "num_test": len(test),
        }
    (MODELS_DIR / "training_metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
