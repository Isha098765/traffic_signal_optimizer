# PROJECT PLAN

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0 | **Date:** 2026-08-25  

---

## Overview

15 phases in strict dependency order. Each phase ends with a verification checkpoint before the next begins.

---

## PHASE 0 — Architecture & Repository Setup ✅ (COMPLETE)

**Goal:** Repository structure, documentation, environment files.  
**Deliverables:** Folder structure, all doc files, `.env.example` skeleton, `.gitignore`  
**Verify:** Docs readable, structure exists.  
**Effort:** 0.5d | **Risk:** Low

---

## PHASE 1 — SUMO Four-Way Intersection + Fixed-Time Controller

**Goal:** Working SUMO simulation with fixed signal timing.  
**Deliverables:** `crossroads.net.xml`, `balanced.rou.xml`, `fixed_time_controller.py`, `run_simulation.py`  
**Verify:** SUMO GUI shows vehicles moving; no Python errors.  
**Effort:** 1–2d | **Risk:** Medium | **Depends:** SUMO installed, SUMO_HOME set

---

## PHASE 2 — Traffic Metrics Extraction from SUMO

**Goal:** Collect per-vehicle metrics via TraCI subscriptions.  
**Deliverables:** `metrics_collector.py`, per-run CSV, unit tests  
**Verify:** CSV shows correct waiting times matching SUMO stats.  
**Effort:** 1d | **Risk:** Low | **Depends:** Phase 1

---

## PHASE 3 — Adaptive Signal Heuristic

**Goal:** Adaptive controller that changes signal timing based on queue length.  
**Deliverables:** `heuristic_optimizer.py`, `signal_constraints.yaml`, `adaptive_controller.py`, tests  
**Verify:** Signal timings change dynamically in SUMO; logs show decisions.  
**Effort:** 1–2d | **Risk:** Medium | **Depends:** Phase 2

---

## PHASE 4 — Fixed vs. Adaptive Evaluation (MVP BOUNDARY)

**Goal:** Measure actual improvement of adaptive over fixed-time control.  
**Deliverables:** All 7 route files, `run_experiment.py`, comparison JSON + charts  
**Verify:** JSON shows different metrics for fixed vs adaptive; charts generated.  
**Effort:** 1–2d | **Risk:** Low | **Depends:** Phase 3

> ✅ **After Phase 4: MVP is complete.** Fixed vs. adaptive comparison with real measurements.

---

## PHASE 5 — Vehicle Detection (YOLO)

**Goal:** Detect and classify vehicles from traffic video.  
**Deliverables:** `detector.py` (abstract), `yolo_detector.py`, `detect.py` CLI, output CSV/video  
**Verify:** CLI works on sample video; annotated video shows boxes.  
**Effort:** 1d | **Risk:** Low | **Depends:** `pip install ultralytics`

---

## PHASE 6 — Vehicle Tracking + Lane Assignment

**Goal:** Track vehicles across frames; assign to N/S/E/W.  
**Deliverables:** `tracker.py`, `lane_assigner.py`, `intersection.json`, tests  
**Verify:** Vehicles have persistent IDs; correct direction assignment.  
**Effort:** 1–2d | **Risk:** Medium | **Depends:** Phase 5

---

## PHASE 7 — Feature Extraction from Video

**Goal:** Compute all traffic features from tracked vehicles.  
**Deliverables:** `extractor.py`, `congestion.py`, `congestion.yaml`, feature CSV, tests  
**Verify:** Congestion score increases as vehicles stop; values are realistic.  
**Effort:** 1–2d | **Risk:** Low | **Depends:** Phase 6

---

## PHASE 8 — Congestion Prediction ML

**Goal:** Train and evaluate ML models for congestion forecasting.  
**Deliverables:** `train.py`, `predictor.py`, `evaluate.py`, model artifacts, evaluation report, SHAP report, synthetic data generator  
**Verify:** Training runs; MAE/RMSE/R² per model per horizon reported; inference <50ms.  
**Effort:** 2–3d | **Risk:** Medium | **Depends:** Phase 7 or synthetic data

---

## PHASE 9 — Integrate Prediction with Optimizer

**Goal:** Adaptive controller uses ML predictions to drive signal decisions.  
**Deliverables:** Updated `adaptive_controller.py` (uses Predictor), integration test  
**Verify:** Signal logs show predicted congestion as reason; metrics differ from heuristic-only.  
**Effort:** 1d | **Risk:** Low | **Depends:** Phases 3, 8

---

## PHASE 10 — FastAPI Backend

**Goal:** REST API serving all data to the frontend.  
**Deliverables:** FastAPI app with routes, services, models, schemas, migrations, API tests  
**Verify:** `pytest tests/api/` passes; all endpoints return correct schemas.  
**Effort:** 2–3d | **Risk:** Medium | **Depends:** Phases 4, 9

---

## PHASE 11 — React Dashboard

**Goal:** Professional dashboard visualizing all system outputs.  
**Deliverables:** React + Vite + TS app with all 7 sections, Recharts, SVG intersection  
**Verify:** Dashboard loads; charts show real API data; intersection SVG updates.  
**Effort:** 3–5d | **Risk:** Medium | **Depends:** Phase 10

---

## PHASE 12 — Full End-to-End Integration

**Goal:** Complete closed-loop demo working.  
**Deliverables:** `docker-compose.yml`, `.env.example` final, integration test, demo script  
**Verify:** `docker-compose up` starts all services; demo runs end-to-end.  
**Effort:** 1–2d | **Risk:** High | **Depends:** Phases 10, 11

---

## PHASE 13 — Advanced Optimization (Optional)

**Goal:** Genetic Algorithm and/or DQN-based RL controller.  
**Deliverables:** `genetic_optimizer.py`, `rl_agent.py`, trained models, comparison  
**Effort:** 3–5d | **Risk:** High | **Depends:** Phase 9

---

## PHASE 14 — Testing, Benchmarking, Documentation

**Goal:** Full test suite, final benchmarks, polished documentation.  
**Deliverables:** All tests passing, experiment results + charts, all docs finalized, CHANGELOG  
**Verify:** `pytest tests/` all green; README quick-start works.  
**Effort:** 2–3d | **Risk:** Low | **Depends:** All phases

---

## Phase Summary

| Phase | Goal | Effort | Risk |
|-------|------|--------|------|
| 0 | Repo setup | 0.5d | Low |
| 1 | SUMO + fixed signal | 1-2d | Med |
| 2 | Metrics extraction | 1d | Low |
| 3 | Heuristic optimizer | 1-2d | Med |
| **4** | **MVP: Fixed vs Adaptive** | **1-2d** | **Low** |
| 5 | YOLO detection | 1d | Low |
| 6 | Tracking + lanes | 1-2d | Med |
| 7 | Feature extraction | 1-2d | Low |
| 8 | ML prediction | 2-3d | Med |
| 9 | Predict + Optimize | 1d | Low |
| 10 | FastAPI backend | 2-3d | Med |
| 11 | React dashboard | 3-5d | Med |
| 12 | E2E integration | 1-2d | High |
| 13 | RL (optional) | 3-5d | High |
| 14 | Tests + docs | 2-3d | Low |

**Total (without Phase 13):** ~20–32 days

---

## Recommended First Implementation Task

**→ Phase 1: SUMO Network + Fixed Controller**

All other modules depend on having a working simulation. SUMO installation issues should be discovered on Day 1, not after building 8 modules.

**First concrete task:** Install SUMO, set SUMO_HOME, generate four-way intersection network with `netgenerate`, verify vehicles spawn and move through the intersection.
