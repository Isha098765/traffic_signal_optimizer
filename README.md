# Traffic Signal Optimizer

An adaptive traffic signal for a four-way junction, tested in the [SUMO](https://eclipse.dev/sumo/) traffic simulator. It gives green to the direction that needs it most, instead of following a fixed timer.

![Dashboard](docs/screenshots/overview.png)

## Results

Average waiting time per vehicle in seconds, over five simulated runs per scenario:

| Scenario | 45s timer | 10s timer | Adaptive | Adaptive + ML forecast |
|---|---|---|---|---|
| Low traffic | 14.5 | 5.8 | 6.3 | 6.1 |
| Balanced | 14.3 | 5.8 | 5.5 | 5.5 |
| North-heavy | 16.4 | 6.6 | 4.7 | 4.8 |
| East-heavy | 14.8 | 6.8 | 5.4 | 5.2 |
| Peak hour | 15.8 | 6.7 | 6.5 | 6.4 |
| Surge | 13.8 | 5.6 | 4.9 | 4.9 |
| Uneven | 13.8 | 5.5 | 5.2 | 5.1 |
| **Average** | **14.8** | **6.1** | **5.5** | **5.4** |

- Adaptive control cut average waiting by **63%** compared with a 45-second timer.
- Against a 10-second timer, the best of the six fixed timers tried, the gain was **10%**. In low traffic that timer was slightly better.
- Adding the ML forecast made little difference (1%).

All 140 runs are saved in [`benchmark.json`](experiments/results/benchmark.json). Reproduce them with `python scripts/run_experiment.py` (about 10 minutes).

## How it works

1. Every 5 seconds the controller reads the queue, waiting time and density on each approach from SUMO.
2. A weighted score decides whether north-south or east-west should be green.
3. Green lasts between 10 and 90 seconds, and every change goes through 3 seconds of yellow and 2 seconds of all-red.

Optionally, XGBoost models add a congestion forecast to the score. They are trained on synthetic data. On an unseen day the 5-minute model has a mean error of 12.8 points on a 0-100 scale, against 15.0 for assuming nothing changes.

The dashboard replays one recorded simulation and can run new ones.

![Benchmark page](docs/screenshots/benchmarks.png)

## Run it

You need Python 3.10+ and Node.js 18+.

```bash
git clone https://github.com/Isha098765/traffic_signal_optimizer.git
cd traffic_signal_optimizer
pip install -r requirements-dev.txt
```

This installs SUMO too. Run one simulation:

```bash
python simulation/run_simulation.py --scenario north_heavy --controller adaptive
```

Start the dashboard with two terminals:

```bash
python -m uvicorn backend.app.main:app --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000. Run the tests with `python -m pytest`.

## Project structure

| Folder | Contents |
|---|---|
| `simulation/` | Road network, traffic scenarios and signal controllers |
| `ml/` | Signal scoring, congestion forecast, and video detection |
| `backend/` | FastAPI server |
| `frontend/` | React and TypeScript dashboard |
| `scripts/` | Benchmark, dashboard recording and network building |
| `tests/` | Unit, API and SUMO tests |
| `docs/planning/` | Original design documents |

## Limitations

- Everything is simulated: one junction with made-up traffic levels, no pedestrians, and driving on the right.
- Left and right turns share the green with traffic going straight.
- Video detection (`ml/detection/detect.py`) uses YOLOv8 with a simple overlap-based tracker. It is separate from the signal controller and has not been tested on real footage.
- This is a study project and must not control real traffic signals.

## Team

| Name | Enrollment No. |
|---|---|
| Isha Jain | EN23CS301446 |
| Ishan Ameriya | EN23CS301451 |
| Harshvardhan Singh Chauhan | EN23CS301427 |
