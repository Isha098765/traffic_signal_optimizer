# SYSTEM ARCHITECTURE

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0  

---

## 1. High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                     INPUT LAYER                                  │
│                                                                  │
│  ┌─────────────────────┐        ┌─────────────────────────────┐ │
│  │   Traffic Video     │        │   SUMO Simulation           │ │
│  │   (MP4 / RTSP)      │        │   (TraCI interface)         │ │
│  └──────────┬──────────┘        └──────────────┬──────────────┘ │
└─────────────┼────────────────────────────────── ┼───────────────┘
              ↓                                    ↓
┌──────────────────────────────────────────────────────────────────┐
│                   PERCEPTION LAYER                               │
│                                                                  │
│  ┌──────────────────────┐   ┌──────────────────────────────────┐ │
│  │ Vehicle Detection    │   │ SUMO State Reader                │ │
│  │ YOLOv8 (PyTorch)     │   │ (vehicle positions, speeds)      │ │
│  └──────────┬───────────┘   └──────────────────────────────────┘ │
│             ↓                                                    │
│  ┌──────────────────────┐                                        │
│  │ Vehicle Tracking     │                                        │
│  │ ByteTrack            │                                        │
│  └──────────┬───────────┘                                        │
└─────────────┼────────────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   FEATURE LAYER                                  │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ Lane Assignment                                             │ │
│  │ (configurable polygon regions per direction N/S/E/W)       │ │
│  └──────────┬──────────────────────────────────────────────────┘ │
│             ↓                                                    │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ Traffic Feature Extractor                                   │ │
│  │ count / speed / queue / occupancy / density / headway       │ │
│  │ (30s / 1min / 5min windows)                                 │ │
│  └──────────┬──────────────────────────────────────────────────┘ │
└─────────────┼────────────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   INTELLIGENCE LAYER                             │
│                                                                  │
│  ┌───────────────────────┐   ┌──────────────────────────────┐   │
│  │ Congestion Estimator  │   │ Congestion Predictor         │   │
│  │ Weighted heuristic    │   │ XGBoost / LSTM               │   │
│  │ score 0-100           │   │ +5min / +10min / +15min      │   │
│  └───────────┬───────────┘   └────────────────┬─────────────┘   │
│              └───────────────┬─────────────────┘                │
│                              ↓                                   │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ Signal Optimizer                                          │   │
│  │ Heuristic (MVP) → Genetic Algorithm → optional DQN        │   │
│  │ Input:  traffic state + prediction                        │   │
│  │ Output: phase, green duration, explanation                │   │
│  └───────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   SIMULATION LAYER                               │
│                                                                  │
│  ┌──────────────────────┐   ┌──────────────────────────────┐    │
│  │ SUMO + TraCI         │   │ Performance Evaluator        │    │
│  │ Fixed-time ctrl      │   │ waiting time / queue /       │    │
│  │ AI adaptive ctrl     │   │ throughput / travel time     │    │
│  └──────────────────────┘   └──────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   PERSISTENCE LAYER                              │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │  PostgreSQL                                                  │ │
│  │  intersections / lanes / traffic_observations /              │ │
│  │  predictions / signal_decisions / simulation_runs /          │ │
│  │  experiments                                                 │ │
│  └──────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                             │
│                                                                  │
│  ┌──────────────────────┐   ┌──────────────────────────────┐    │
│  │ FastAPI Backend      │   │ React Dashboard              │    │
│  │ /api/...             │   │ (Vite + TypeScript)          │    │
│  └──────────────────────┘   └──────────────────────────────┘    │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. Module Descriptions

### 2.1 Vehicle Detection (`ml/detection/`)

- **Technology:** YOLOv8 via Ultralytics
- **Input:** Video frames (BGR, OpenCV)
- **Output:** List of `DetectionRecord` per frame
- **Key interface:**
  ```python
  class Detector(ABC):
      def detect(self, frame: np.ndarray) -> List[DetectionRecord]: ...
  ```
- **Replaceability:** Abstract `Detector` interface allows swapping YOLOv8 for RT-DETR or any future model.

### 2.2 Vehicle Tracking (`ml/tracking/`)

- **Technology:** ByteTrack
- **Input:** `List[DetectionRecord]` per frame
- **Output:** `List[TrackedVehicle]` with unique IDs and trajectories
- **Key interface:**
  ```python
  class Tracker(ABC):
      def update(self, detections: List[DetectionRecord]) -> List[TrackedVehicle]: ...
  ```

### 2.3 Lane Assignment (`ml/features/lane_assigner.py`)

- Configurable polygon regions loaded from `simulation/configs/intersection.json`
- Uses point-in-polygon (Shapely) to assign direction N/S/E/W
- Trajectory direction used for disambiguation

### 2.4 Feature Extraction (`ml/features/extractor.py`)

- Maintains rolling time windows (30s, 1min, 5min)
- Computes all metrics per direction per window
- Outputs `TrafficObservation` Pydantic/dataclass records
- Stored to PostgreSQL via SQLAlchemy

### 2.5 Congestion Estimator (`ml/features/congestion.py`)

- Transparent, formula-based (no black box)
- Normalized weighted sum:
  ```
  score = w1·density_norm + w2·queue_norm + w3·(1-speed_norm) + w4·occupancy_norm
  score_0_100 = min(100, score * 100)
  ```
- Configurable weights in `ml/configs/congestion.yaml`

### 2.6 Congestion Predictor (`ml/prediction/`)

- Scikit-learn pipelines with preprocessing
- Models: LinearRegression, RandomForest, XGBoost, optional LSTM
- Three prediction heads: +5min, +10min, +15min
- Model artifacts saved under `experiments/results/models/`

### 2.7 Signal Optimizer (`ml/optimization/`)

- **Heuristic (MVP):** Priority score per phase based on weighted features
- **GA (optional):** Uses DEAP library for population-based search
- **DQN (optional):** Stable-Baselines3 + custom Gym environment
- Outputs `SignalDecision` with full explanation text

### 2.8 SUMO Simulation (`simulation/`)

- Single four-way intersection network (`crossroads.net.xml`)
- Seven demand profiles as `*.rou.xml` files
- `controllers/fixed_time_controller.py` — hard-coded phase timings
- `controllers/adaptive_controller.py` — AI-driven via TraCI

### 2.9 Performance Evaluator (`ml/evaluation/`)

- Subscribes to SUMO vehicle telemetry via TraCI
- Collects per-vehicle waiting time, travel time, stops
- Aggregates per-scenario metrics and stores to `experiments/results/`
- Generates comparison charts via matplotlib

### 2.10 Backend (`backend/`)

- FastAPI app with service layer
- SQLAlchemy ORM with Alembic migrations
- Background task queue for simulation runs (asyncio / Celery)
- Pydantic v2 request/response schemas

### 2.11 Dashboard (`frontend/`)

- React 18 + Vite + TypeScript
- React Router for section navigation
- Recharts for time-series charts
- Custom SVG intersection visualizer
- All data fetched from FastAPI — no mocked data

---

## 3. Data Flow

```
Video Frame
  → Detector.detect() → List[DetectionRecord]
  → Tracker.update()  → List[TrackedVehicle]
  → LaneAssigner.assign() → TrackedVehicle with direction
  → FeatureExtractor.update() → TrafficObservation
  → CongestionEstimator.score() → CongestionState
  → Predictor.predict() → CongestionForecast
  → SignalOptimizer.optimize() → SignalDecision
  → SUMO TraCI → apply_phase(phase, duration)
  → PerformanceEvaluator.collect() → Metrics
  → FastAPI → React Dashboard
```

---

## 4. Mode Switching

```
MODE 1: Video Analysis
  VideoCapture → YOLOv8 → ByteTrack → FeatureExtractor

MODE 2: SUMO Simulation
  TraCI.getVehicles() → (skip detection/tracking)
  → directVehicleState → FeatureExtractor

The FeatureExtractor onwards is mode-agnostic.
```

---

## 5. Configuration Strategy

| Component | Config File |
|-----------|-------------|
| Lane polygons | `simulation/configs/intersection.json` |
| Congestion weights | `ml/configs/congestion.yaml` |
| Signal constraints | `ml/configs/signal_constraints.yaml` |
| ML hyperparameters | `ml/configs/model_config.yaml` |
| SUMO scenarios | `simulation/configs/scenarios.yaml` |
| Global environment | `.env` |

---

## 6. Database Schema (Overview)

```sql
intersections        → id, name, lat, lon, config_json
lanes                → id, intersection_id, direction, polygon_json
traffic_observations → id, lane_id, timestamp, window_seconds, vehicle_count, ...
vehicle_observations → id, track_id, lane_id, timestamp, speed, ...
traffic_predictions  → id, lane_id, predicted_at, horizon_min, congestion_score, ...
signal_phases        → id, intersection_id, phase_name, lanes_green
signal_decisions     → id, intersection_id, timestamp, phase, green_duration, reason, ...
simulation_runs      → id, scenario, controller_type, started_at, completed_at
simulation_metrics   → id, run_id, metric_name, metric_value
experiments          → id, name, description, created_at
```

---

## 7. Technology Stack Summary

| Layer | Technology |
|-------|------------|
| Detection | YOLOv8 (Ultralytics) + PyTorch |
| Tracking | ByteTrack |
| Feature Engineering | NumPy, Pandas |
| ML Prediction | scikit-learn, XGBoost, optional Keras LSTM |
| Optimization | Custom heuristic, optional DEAP GA, optional SB3 DQN |
| Simulation | SUMO 1.18+, TraCI (Python) |
| Backend | Python 3.10+, FastAPI, Pydantic v2, SQLAlchemy 2 |
| Database | PostgreSQL 15 |
| Frontend | React 18, Vite, TypeScript, Recharts |
| Infrastructure | Docker, Docker Compose |
| Testing | pytest, httpx |
