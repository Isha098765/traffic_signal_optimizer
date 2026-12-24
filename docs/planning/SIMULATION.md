# SUMO SIMULATION

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0  

---

## 1. SUMO Version

Target: **SUMO 1.18+**  
Python TraCI: `traci` package (shipped with SUMO)  
Alternative: `libsumo` for performance-critical scenarios.

---

## 2. Network Design

### File: `simulation/networks/crossroads.net.xml`

Four-way signalized intersection:

```
           NORTH
             ↑↓
WEST ←→ ----[+]---- ←→ EAST
             ↑↓
           SOUTH
```

**Network properties:**
- 4 approaches, each with 2 lanes (one per direction)
- Lane width: 3.5m (standard)
- Speed limit: 50 km/h on all approaches
- Approach length: 300m each (sufficient for queue formation)
- Turn movements: straight through and right turn only (simplified)
- Traffic light controlled intersection: 2 signal phases

**Generation:** `netgenerate` or `netedit` (documented in `scripts/generate_network.sh`)

---

## 3. Traffic Demand (Route Files)

### `simulation/routes/`

| File | Scenario | veh/hour (total) | Description |
|------|----------|-------------------|-------------|
| `low.rou.xml` | 1 - Low | 200 | Light traffic all directions |
| `balanced.rou.xml` | 2 - Balanced | 800 | Even distribution N/S/E/W |
| `north_heavy.rou.xml` | 3 - North-heavy | 1000 | 60% from North |
| `east_heavy.rou.xml` | 4 - East-heavy | 1000 | 60% from East |
| `peak_hour.rou.xml` | 5 - Peak hour | 1600 | All directions heavy |
| `surge.rou.xml` | 6 - Surge | 800→1600 | Sudden spike at t=300s |
| `uneven.rou.xml` | 7 - Uneven | 1200 | Random uneven distribution |

Vehicle type mix per file:
- Car: 70%
- Motorcycle: 15%
- Bus: 5%
- Truck: 10%

---

## 4. Signal Programs

### Fixed-Time Controller

**File:** `simulation/controllers/fixed_time_controller.py`

Hard-coded timing for all scenarios:

```
Phase A (NS Green):  45 seconds
Phase A Yellow:       3 seconds
All Red:              2 seconds
Phase B (EW Green):  45 seconds
Phase B Yellow:       3 seconds
All Red:              2 seconds
Total cycle:         100 seconds
```

Implementation uses SUMO's built-in `<tlLogic>` XML definition:

```xml
<tlLogic id="center" type="static" programID="fixed" offset="0">
  <phase duration="45" state="GGrrGGrr"/>
  <phase duration="3"  state="yyrryyrr"/>
  <phase duration="2"  state="rrrrrrrr"/>
  <phase duration="45" state="rrGGrrGG"/>
  <phase duration="3"  state="rryyrryy"/>
  <phase duration="2"  state="rrrrrrrr"/>
</tlLogic>
```

### Adaptive Controller

**File:** `simulation/controllers/adaptive_controller.py`

Uses TraCI to override signal timings dynamically based on the AI optimizer output:

```python
import traci

class AdaptiveController:
    def __init__(self, optimizer, predictor, feature_extractor):
        self.optimizer = optimizer
        self.predictor = predictor
        self.extractor = feature_extractor
        self.tl_id = "center"

    def step(self, sim_time: float):
        # 1. Read vehicle data from SUMO
        vehicles = self._read_sumo_state()
        
        # 2. Extract traffic features
        obs = self.extractor.update(vehicles, sim_time)
        
        # 3. Predict future congestion
        forecast = self.predictor.predict(obs)
        
        # 4. Optimize signal
        decision = self.optimizer.optimize(obs, forecast)
        
        # 5. Apply to SUMO via TraCI
        traci.trafficlight.setPhase(self.tl_id, decision.phase_index)
        traci.trafficlight.setPhaseDuration(self.tl_id, decision.green_duration)
        
        # 6. Log decision
        self._log_decision(decision, sim_time)
```

---

## 5. Simulation Runner

**File:** `simulation/run_simulation.py`

```bash
# Run fixed-time baseline on balanced scenario
python simulation/run_simulation.py \
  --controller fixed \
  --scenario balanced \
  --seed 42 \
  --output experiments/results/fixed_balanced_seed42.json

# Run adaptive on same scenario
python simulation/run_simulation.py \
  --controller adaptive \
  --scenario balanced \
  --seed 42 \
  --output experiments/results/adaptive_balanced_seed42.json
```

---

## 6. Performance Metrics Collection

Via TraCI subscriptions:

```python
# Subscribe to vehicle telemetry
traci.vehicle.subscribe(veh_id, [
    traci.constants.VAR_WAITING_TIME,
    traci.constants.VAR_SPEED,
    traci.constants.VAR_LANEPOSITION,
    traci.constants.VAR_LANE_ID,
    traci.constants.VAR_STOPSTATE,
])
```

Metrics collected per simulation run:

| Metric | Collection Method |
|--------|------------------|
| Waiting time (per vehicle) | VAR_WAITING_TIME accumulated |
| Travel time (per vehicle) | departure → arrival time |
| Queue length (per approach) | stopped vehicles per lane at each timestep |
| Throughput | vehicles that reached destination |
| Number of stops | VAR_STOPSTATE changes |
| Average speed | VAR_SPEED averaged |

---

## 7. Scenario Execution Plan

For each scenario, run:

```
Fixed-time: seeds [42, 123, 456, 789, 1000]  (5 runs)
Adaptive:   seeds [42, 123, 456, 789, 1000]  (5 runs)
```

Results averaged across seeds for statistical robustness.

---

## 8. SUMO Configuration Files

```
simulation/
├── networks/
│   └── crossroads.net.xml          # Road network
├── routes/
│   ├── low.rou.xml
│   ├── balanced.rou.xml
│   ├── north_heavy.rou.xml
│   ├── east_heavy.rou.xml
│   ├── peak_hour.rou.xml
│   ├── surge.rou.xml
│   └── uneven.rou.xml
├── configs/
│   ├── intersection.json           # Lane polygon config
│   ├── scenarios.yaml              # Scenario parameters
│   ├── fixed_balanced.sumocfg      # SUMO config for fixed + balanced
│   ├── adaptive_balanced.sumocfg   # etc.
│   └── ...
└── controllers/
    ├── fixed_time_controller.py
    └── adaptive_controller.py
```

---

## 9. Integration with ML Pipeline

The SUMO adaptive controller uses the **same ML pipeline** as the video-analysis mode:

```
SUMO vehicle state  →  FeatureExtractor  →  CongestionEstimator
                                         →  CongestionPredictor
                                         →  SignalOptimizer
                                         →  TraCI commands
```

This ensures code reuse and verifiable behavior.

---

## 10. Demo Scenario

For the final demonstration:

```
1. Start SUMO with balanced traffic (Scenario 2)
2. At t=300s, inject traffic surge from North (spike to 3x normal)
3. Fixed controller: continues fixed 45s/45s cycle → queue builds on North approach
4. Adaptive controller: detects surge → predicts HIGH congestion → extends NS green to ~70s
5. Dashboard shows real-time queue difference
6. At end: print measured waiting time comparison
```
