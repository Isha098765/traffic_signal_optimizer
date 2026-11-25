# PROJECT REQUIREMENTS SPECIFICATION

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization Using AI/ML  
**Author:** CSE Final Year Student  
**Version:** 1.0  
**Date:** 2026-08-25  

---

## 1. Overview

The system is a complete, end-to-end AI/ML traffic management platform targeting a four-way intersection. It detects, tracks, and classifies vehicles from video or SUMO simulation, extracts traffic features, predicts future congestion, and dynamically optimizes traffic signal timings — with all results surfaced in a professional React dashboard.

---

## 2. Functional Requirements

### FR-01: Vehicle Detection

| ID | Requirement |
|----|-------------|
| FR-01.1 | The system MUST detect vehicles from video frames using YOLO. |
| FR-01.2 | Classes supported: car, motorcycle, bus, truck. |
| FR-01.3 | Detection output MUST include: vehicle_id, timestamp, frame_number, class, confidence, bounding_box (x1,y1,x2,y2), center_x, center_y. |
| FR-01.4 | Configurable confidence threshold. |
| FR-01.5 | Annotated output video and structured CSV/JSON output. |
| FR-01.6 | Must be independently executable from command line. |

### FR-02: Vehicle Tracking

| ID | Requirement |
|----|-------------|
| FR-02.1 | System MUST track vehicles across frames using ByteTrack or equivalent. |
| FR-02.2 | Each tracked vehicle MUST have: unique ID, vehicle type, position, trajectory, first/last-seen timestamps, estimated speed, lane/direction. |
| FR-02.3 | Duplicate counting MUST be prevented. |
| FR-02.4 | Track data MUST be independently testable. |

### FR-03: Lane & Direction Assignment

| ID | Requirement |
|----|-------------|
| FR-03.1 | Four-way intersection with N/S/E/W directions. |
| FR-03.2 | Lane regions/polygons MUST be configurable (JSON/YAML). |
| FR-03.3 | Vehicle assigned based on position + trajectory. |
| FR-03.4 | No hard-coded image coordinates in application logic. |

### FR-04: Traffic Feature Extraction

| ID | Requirement |
|----|-------------|
| FR-04.1 | Per-lane, per-time-window metrics: vehicle_count, car/motorcycle/bus/truck_count, average_speed, stopped_vehicle_count, queue_length, lane_occupancy, traffic_density, average_headway, number_of_arrivals, number_of_departures. |
| FR-04.2 | Time windows: 30s, 1min, 5min. |
| FR-04.3 | Historical features stored in PostgreSQL. |
| FR-04.4 | Feature pipeline MUST be reusable by ML system. |

### FR-05: Congestion Estimation (Current)

| ID | Requirement |
|----|-------------|
| FR-05.1 | Congestion score 0–100 computed from normalized features (density, queue length, speed, occupancy). |
| FR-05.2 | Congestion levels: LOW / MODERATE / HIGH / SEVERE. |
| FR-05.3 | Formula MUST be configurable and documented. |
| FR-05.4 | Must NOT rely on a black-box model for current estimation. |

### FR-06: Congestion Prediction (ML)

| ID | Requirement |
|----|-------------|
| FR-06.1 | Predict congestion at +5, +10, +15 minutes. |
| FR-06.2 | Input features include: timestamp, hour, day_of_week, vehicle_count, average_speed, queue_length, occupancy, density, stopped_count, previous states, direction, lane. |
| FR-06.3 | Baseline models: Linear Regression, Random Forest, XGBoost. |
| FR-06.4 | Optional: LSTM, GRU. |
| FR-06.5 | Evaluation metrics: MAE, RMSE, R², classification metrics. |
| FR-06.6 | Model selection MUST be based on measured results, not assumption. |
| FR-06.7 | Training, validation, inference, and evaluation scripts required. |

### FR-07: Signal Optimization

| ID | Requirement |
|----|-------------|
| FR-07.1 | Optimizer receives current + predicted traffic state per direction. |
| FR-07.2 | Outputs: recommended phase, green duration, next phase, expected queue reduction. |
| FR-07.3 | Constraints: min/max green time, yellow time, all-red clearance, no unsafe switching. |
| FR-07.4 | Objective: minimize weighted combination of waiting time, queue length, stops, congestion. |
| FR-07.5 | Baseline: weighted adaptive heuristic. Optional: GA, DQN. |
| FR-07.6 | Every signal decision MUST be logged with full explanation. |

### FR-08: SUMO Simulation

| ID | Requirement |
|----|-------------|
| FR-08.1 | Realistic four-way intersection in SUMO. |
| FR-08.2 | Seven traffic scenarios (Low, Balanced, North-heavy, East-heavy, Peak, Surge, Uneven). |
| FR-08.3 | Fixed-time controller and AI/ML adaptive controller. |
| FR-08.4 | TraCI used for Python–SUMO communication. |
| FR-08.5 | Adaptive controller MUST actually change signal timings. |
| FR-08.6 | Results MUST NOT be faked. |

### FR-09: Performance Evaluation

| ID | Requirement |
|----|-------------|
| FR-09.1 | Metrics: avg/total waiting time, avg travel time, max/avg queue length, throughput, number of stops, avg speed, congestion duration. |
| FR-09.2 | Multiple seeds/scenarios. |
| FR-09.3 | Absolute and percentage improvements calculated and stored. |
| FR-09.4 | Charts generated automatically. |
| FR-09.5 | No hard-coded performance numbers. |

### FR-10: Backend API

| ID | Requirement |
|----|-------------|
| FR-10.1 | FastAPI with Pydantic schemas. |
| FR-10.2 | Endpoints per API.md. |
| FR-10.3 | ML logic in service layer, not route handlers. |
| FR-10.4 | Proper error handling and HTTP status codes. |

### FR-11: React Dashboard

| ID | Requirement |
|----|-------------|
| FR-11.1 | Sections: Overview, Live Intersection, Vehicle Analytics, Congestion Prediction, Signal Optimization, Simulation Comparison, Experiments. |
| FR-11.2 | Professional design with charts (Recharts/Plotly). |
| FR-11.3 | Real data from API — no mocked dashboard data. |
| FR-11.4 | Must clearly indicate simulation/experimental status. |

---

## 3. Non-Functional Requirements

| ID | Requirement |
|----|-------------|
| NFR-01 | System runs fully locally via `docker-compose up`. |
| NFR-02 | All ML experiments are reproducible. |
| NFR-03 | No secrets committed to Git. |
| NFR-04 | All modules independently testable. |
| NFR-05 | Type hints used throughout Python code. |
| NFR-06 | Configuration-driven design (no magic constants in code). |
| NFR-07 | Every reported improvement derived from actual experiments. |
| NFR-08 | Demo works without proprietary data (synthetic data provided). |
| NFR-09 | Another developer can understand and reproduce the project. |

---

## 4. Out of Scope

- Real-world traffic signal hardware control
- Mobile application
- Multi-city deployment
- Cloud infrastructure (beyond Docker Compose)
- Proprietary dataset integration (no auto-download)
