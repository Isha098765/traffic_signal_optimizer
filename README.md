# 🚦 Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization Using AI/ML

> **CSE Final Year Major Project** — A complete, end-to-end AI/ML traffic management platform.

---

## Project Vision

This system detects vehicles from traffic video, tracks them, estimates traffic conditions, predicts future congestion, dynamically optimizes traffic signal timings, and demonstrates improvements through a realistic SUMO traffic simulation — all displayed on a professional React dashboard.

```
Traffic Video / SUMO Simulation
→ Vehicle Detection (YOLO)
→ Vehicle Tracking (ByteTrack)
→ Lane Assignment
→ Feature Extraction (count/speed/queue/occupancy/density)
→ Congestion Estimation + Prediction (XGBoost / LSTM)
→ Adaptive Signal Optimization (Heuristic → GA → optional RL)
→ SUMO Simulation + TraCI
→ Performance Evaluation
→ FastAPI Backend
→ React Dashboard
```

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- SUMO 1.18+
- PostgreSQL 15+

### Installation

```bash
# Clone the repo
git clone <repo-url>
cd ai-traffic-optimizer

# Copy environment template
cp .env.example .env

# Start all services via Docker
docker-compose up --build

# OR run locally (see docs/SETUP.md)
```

### Run SUMO Simulation (Phase 1)

```bash
cd simulation
python controllers/fixed_time_controller.py --scenario balanced
```

### Run Video Detection (Phase 5)

```bash
cd ml/detection
python detect.py --input ../../datasets/raw/sample.mp4 --output ../../datasets/processed/
```

### Run Dashboard

```bash
cd frontend
npm install && npm run dev
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture and design |
| [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md) | Full requirements specification |
| [PROJECT_PLAN.md](PROJECT_PLAN.md) | Phased implementation plan |
| [DATASET.md](DATASET.md) | Data sources and strategy |
| [ML_METHODOLOGY.md](ML_METHODOLOGY.md) | ML models and training approach |
| [OPTIMIZATION.md](OPTIMIZATION.md) | Signal optimization algorithm |
| [SIMULATION.md](SIMULATION.md) | SUMO simulation design |
| [API.md](API.md) | FastAPI endpoint reference |
| [DECISIONS.md](DECISIONS.md) | Architecture decision records |
| [TESTING.md](TESTING.md) | Testing strategy |
| [EXPERIMENTS.md](EXPERIMENTS.md) | Experiment results |
| [CHANGELOG.md](CHANGELOG.md) | Version history |

---

## Project Structure

```
ai-traffic-optimizer/
├── frontend/           React + Vite + TypeScript dashboard
├── backend/            FastAPI + SQLAlchemy + PostgreSQL
├── ml/                 Detection, tracking, prediction, optimization
├── simulation/         SUMO networks, routes, controllers
├── datasets/           Raw, processed, and generated data
├── experiments/        Baseline, prediction, optimization results
├── tests/              Unit, integration, and API tests
├── docs/               Architecture, methodology, decisions
└── scripts/            Utility scripts
```

---

## Safety Notice

> ⚠️ This is a **research and prototype system**. Signal recommendations are for simulation and academic purposes only. This system must NOT be used to directly control real-world traffic signals.

---

## License

MIT License — see [LICENSE](LICENSE)
