# AGENTS.md — AI Agent Guidelines

This file defines how AI agents should operate within this repository.

---

## Repository Map

See "Project structure" in [README.md](README.md).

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

## Configuration

- `ml/configs/congestion.yaml`: congestion formula weights
- `ml/configs/signal_constraints.yaml`: signal timing limits
- `simulation/configs/intersection.json`: lane areas for video

---

## Testing Requirements

Before marking any phase complete:

```bash
python -m pytest
```

---

## When Adding a New Module

1. Create an abstract interface first (ABC class)
2. Write a concrete implementation
3. Write tests
4. Wire into the pipeline
5. Update CHANGELOG.md
