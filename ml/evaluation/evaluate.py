"""Save XGBoost feature importance for each forecast model.  python ml/evaluation/evaluate.py"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.prediction.predictor import CongestionPredictor

MODELS_DIR = ROOT / "experiments" / "results" / "models"
predictor = CongestionPredictor(MODELS_DIR)
report = {}
for minutes, model in predictor.models.items():
    pairs = zip(predictor.FEATURE_NAMES, (round(float(v), 4) for v in model.feature_importances_))
    report[f"horizon_{minutes}min"] = {"feature_importances": dict(sorted(pairs, key=lambda p: -p[1]))}
(MODELS_DIR / "feature_importance.json").write_text(json.dumps(report, indent=2) + "\n")
print("Saved feature_importance.json")
