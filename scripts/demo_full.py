"""
scripts/demo_full.py

Unified Master Demo Script for AI Traffic Optimizer.
Runs:
  1. Config & network generation
  2. Dataset creation
  3. ML Model training & evaluation
  4. Simulation runner demo
  5. FastAPI backend validation

Usage:
    python scripts/demo_full.py
"""

from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import subprocess


def run_cmd(cmd: list[str], desc: str):
    print(f"\n[DEMO STEP] {desc}...")
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print(f"[FAIL] {desc}")
        sys.exit(res.returncode)
    print(f"[OK] {desc}")


def main():
    print("=" * 70)
    print(" AI TRAFFIC OPTIMIZER -- FULL END-TO-END DEMONSTRATION")
    print("=" * 70)

    # 1. Configs & Networks
    run_cmd([sys.executable, "scripts/write_configs.py"], "Write default YAML configs")
    run_cmd([sys.executable, "scripts/generate_network.py"], "Generate route XMLs and intersection configs")

    # 2. Dataset & ML Training
    run_cmd([sys.executable, "ml/prediction/synthetic_data.py"], "Generate synthetic traffic dataset")
    run_cmd([sys.executable, "ml/training/train.py"], "Train ML congestion prediction models")
    run_cmd([sys.executable, "ml/evaluation/evaluate.py"], "Evaluate models and compute SHAP feature importances")

    # 3. Simulation Benchmark
    run_cmd([sys.executable, "simulation/run_simulation.py", "--demo"], "Run baseline vs adaptive simulation demo")

    # 4. Backend validation
    run_cmd([sys.executable, "-c", "from backend.app.main import app; print('Backend FastAPI app validated OK!')"], "Validate FastAPI backend")

    print("\n" + "=" * 70)
    print(" ALL STEPS COMPLETED SUCCESSFULLY!")
    print(" To start the platform:")
    print("   1. Backend API:  python -m uvicorn backend.app.main:app --port 8000")
    print("   2. React UI:     cd frontend && npm run dev")
    print("=" * 70)


if __name__ == "__main__":
    main()
