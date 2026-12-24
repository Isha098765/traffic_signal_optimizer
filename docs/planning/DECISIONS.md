# ARCHITECTURE DECISION RECORDS

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0  

---

## ADR-001: YOLOv8 for Vehicle Detection

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** Use YOLOv8 (Ultralytics) pretrained on COCO with optional fine-tuning on UA-DETRAC.

**Rationale:** State-of-the-art speed/accuracy; pip-installable; COCO already includes required vehicle classes; abstract `Detector` interface allows future model swaps.

---

## ADR-002: ByteTrack for Multi-Object Tracking

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** Implement ByteTrack via the `boxmot` library.

**Rationale:** No re-ID features required (simpler); handles occlusion via low-confidence association; clean Python interface compatible with YOLOv8.

**Alternatives rejected:** DeepSORT (heavier), SORT (loses tracks on occlusion).

---

## ADR-003: SUMO for Traffic Simulation

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** SUMO + TraCI for simulation and training data generation.

**Rationale:** Open-source, widely used in traffic research; TraCI allows real-time Python control; industry standard for signal control research.

**Consequence:** SUMO must be installed separately; SUMO_HOME must be set.

---

## ADR-004: XGBoost as Primary Prediction Model

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** Default to XGBoost regressor. LSTM is an optional comparison only.

**Rationale:** XGBoost consistently outperforms LSTM on tabular time-series; <1ms inference; SHAP explainability. LSTM superiority is an assumption, not a fact — evaluate experimentally.

**Consequence:** If LSTM achieves meaningfully lower MAE at acceptable latency, LSTM replaces XGBoost. Model selection documented in ML_METHODOLOGY.md.

---

## ADR-005: Heuristic Optimizer First, RL Optional

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** Weighted adaptive heuristic as MVP. GA and DQN are optional extensions.

**Rationale:** Heuristic works without training data; RL requires thousands of SUMO episodes; measure what actually works before adding complexity.

---

## ADR-006: PostgreSQL for Persistence

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** PostgreSQL 15 via SQLAlchemy + Alembic.

**Rationale:** Proper indexing for time-series queries; concurrent write support; schema versioning.

**Alternatives rejected:** SQLite (concurrent writes), InfluxDB (operational complexity).

---

## ADR-007: React + Vite + TypeScript for Dashboard

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** React 18 + Vite + TypeScript + Recharts + custom SVG intersection.

**Rationale:** TypeScript catches API shape mismatches; Vite fast HMR; custom SVG gives full visual control.

---

## ADR-008: Docker Compose for Local Orchestration

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** Docker Compose only. No Kubernetes for MVP.

**Rationale:** Single `docker-compose up` for reproducibility. Simpler for local academic demo.

---

## ADR-009: No Real-World Signal Control

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** All "apply signal" operations go to SUMO via TraCI only. Zero hardware interfaces.

**Rationale:** Safety (incorrect timing causes accidents); legal (regulated infrastructure); academic scope.

**Implementation:** Dashboard shows "SIMULATION RECOMMENDATION ONLY" label on all signal outputs.

---

## ADR-010: No Fake Metrics — Zero Tolerance

**Status:** Accepted | **Date:** 2026-08-25

**Decision:** All reported performance numbers come from actual simulation runs stored in the database. Hard-coded performance improvements are forbidden.

**Rationale:** Academic integrity; real improvements will be present if the algorithm works.
