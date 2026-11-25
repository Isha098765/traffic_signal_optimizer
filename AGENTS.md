# AGENTS.md — AI Agent Guidelines

This file defines how AI agents (Antigravity) should operate within this repository.

---

## Repository Map

```
ai-traffic-optimizer/
├── frontend/       React dashboard (TypeScript)
├── backend/        FastAPI + PostgreSQL
├── ml/             All ML: detection, tracking, features, prediction, optimization
├── simulation/     SUMO network, routes, controllers
├── datasets/       Data files (mostly gitignored)
├── experiments/    Results, model artifacts, charts
├── tests/          Unit, integration, API tests
├── scripts/        One-off utility scripts
└── docs/           Architecture, methodology docs
```

---

## Core Rules

1. **Never fake metrics.** All reported performance numbers come from actual runs.
2. **Never hard-code ML outputs.** All predictions come from real trained models.
3. **Build incrementally.** Implement phases in order; verify before moving to next.
4. **Do not overwrite unrelated modules** without reading their code and understanding dependencies.
5. **Verify before marking complete.** A task is done only after running and testing it.
6. **No secrets in code.** All credentials go in `.env` (never committed).

---

## Module Boundaries

| Module | Owner | Do NOT touch without reading |
|--------|-------|------------------------------|
| `ml/detection/` | Detection | tracker.py, extractor.py |
| `ml/tracking/` | Tracking | detector.py, lane_assigner.py |
| `ml/features/` | Feature eng | prediction pipeline |
| `ml/prediction/` | ML prediction | optimizer |
| `ml/optimization/` | Optimizer | prediction outputs |
| `simulation/controllers/` | Simulation | optimizer interface |
| `backend/app/` | Backend | ML service interfaces |
| `frontend/src/` | Frontend | API contracts |

---

## Phase Order (Do Not Skip)

Phase 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 → 12 → (13 optional) → 14

See PROJECT_PLAN.md for full details.

---

## Configuration Files (Always Use)

- `ml/configs/congestion.yaml` — congestion formula weights
- `ml/configs/signal_constraints.yaml` — signal timing limits
- `ml/configs/model_config.yaml` — ML hyperparameters
- `simulation/configs/intersection.json` — lane polygon definitions
- `simulation/configs/scenarios.yaml` — scenario parameters

**Never hard-code these values in Python files.**

---

## Testing Requirements

Before marking any phase complete:

```bash
# Run all tests
pytest tests/

# Run specific module tests
pytest tests/unit/test_features.py
pytest tests/api/test_traffic.py
```

---

## When Adding a New Module

1. Create an abstract interface first (ABC class)
2. Write a concrete implementation
3. Write tests
4. Wire into the pipeline
5. Update ARCHITECTURE.md if the architecture changed
6. Update CHANGELOG.md
