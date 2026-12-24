# SIGNAL OPTIMIZATION

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Version:** 1.0  

---

## 1. Problem Formulation

Given a four-way intersection with two signal phases, determine for each decision cycle:

- **Which phase to activate** (or keep active)
- **For how long** (green duration in seconds)

Subject to:

- Safety constraints (minimum/maximum green time, yellow clearance)
- No unsafe or excessive phase switching
- Measurable reduction in waiting time / queue length

---

## 2. Signal Phase Definition

### Phase A — North/South Green

```
North: GREEN  
South: GREEN  
East:  RED  
West:  RED  
```

### Phase B — East/West Green

```
North: RED  
South: RED  
East:  GREEN  
West:  GREEN  
```

### Transition Sequence

```
Phase A Green → Phase A Yellow (3s) → All Red (2s) → Phase B Green → ...
```

---

## 3. Signal Constraints

| Parameter | Default | Range | Notes |
|-----------|---------|-------|-------|
| min_green | 10s | 5–20s | Safety minimum |
| max_green | 90s | 60–120s | Prevent starvation |
| yellow_time | 3s | 3–5s | Fixed clearance |
| all_red_time | 2s | 1–3s | Safety clearance |
| min_phase_duration | 15s | - | min_green + yellow + all_red |

All parameters configurable via `ml/configs/signal_constraints.yaml`.

---

## 4. Objective Function

### Minimize weighted cost:

```
C(a, t) = w1 · ΣQL(d) + w2 · ΣWT(d) + w3 · N_stops + w4 · P_switch
```

Where:
- `QL(d)` = queue length in direction d (vehicles)
- `WT(d)` = cumulative waiting time in direction d (seconds)
- `N_stops` = total vehicle stops
- `P_switch` = switching penalty (applied when changing phase unnecessarily)
- `w1, w2, w3, w4` = configurable weights

Default weights: `w1=0.4, w2=0.35, w3=0.15, w4=0.10`

---

## 5. Tier 1 — Weighted Adaptive Heuristic (MVP)

### Algorithm

```python
def compute_priority(direction_state, weights):
    """Compute phase priority score."""
    score = (
        weights['queue']   * direction_state.queue_length_norm +
        weights['waiting'] * direction_state.waiting_time_norm +
        weights['density'] * direction_state.density_norm +
        weights['predict'] * direction_state.predicted_congestion_norm
    )
    return score

def optimize(traffic_state, prediction, current_phase, elapsed_time, constraints):
    ns_score = compute_priority(traffic_state.north, weights) + 
               compute_priority(traffic_state.south, weights)
    ew_score = compute_priority(traffic_state.east, weights) + 
               compute_priority(traffic_state.west, weights)
    
    recommended_phase = 'NS' if ns_score > ew_score else 'EW'
    
    # Compute green duration proportional to score
    total_score = ns_score + ew_score
    phase_ratio = max(ns_score, ew_score) / total_score
    green_duration = clamp(
        phase_ratio * constraints.max_green,
        constraints.min_green,
        constraints.max_green
    )
    
    # Enforce minimum green if currently in phase
    if recommended_phase == current_phase and elapsed_time < constraints.min_green:
        recommended_phase = current_phase
        green_duration = constraints.min_green - elapsed_time
    
    return SignalDecision(phase=recommended_phase, green_duration=green_duration, ...)
```

### Complexity: O(1) per decision cycle — real-time capable.

---

## 6. Tier 2 — Genetic Algorithm (Optional Extension)

### Chromosome Representation

```
chromosome = [phase_sequence_length, g1, g2, ..., gN]
```

Where `gi` is the green duration for phase `i` in the upcoming cycle.

### Fitness Function

```
fitness = -C(chromosome)   # minimize cost = maximize negative cost
```

### GA Configuration

| Parameter | Value |
|-----------|-------|
| Population size | 50 |
| Generations | 30 |
| Crossover rate | 0.8 |
| Mutation rate | 0.1 |
| Selection | Tournament (size=3) |

**Library:** DEAP

**When to use:** For planning a multi-cycle lookahead (e.g., optimizing the next 3 cycles together).

---

## 7. Tier 3 — Deep Q-Network (Advanced Extension)

### State Space

```python
state = [
    queue_N, queue_S, queue_E, queue_W,         # vehicles
    count_N, count_S, count_E, count_W,         # vehicle count
    speed_avg,                                   # km/h
    occupancy_avg,                               # 0–1
    current_phase_encoded,                       # 0 or 1
    elapsed_green_normalized,                    # 0–1
]
# state_dim = 12
```

### Action Space

```
0 → Keep current phase
1 → Switch to other phase
```

### Reward Function

```python
def reward(waiting_before, waiting_after, switched):
    reduction = waiting_before - waiting_after
    penalty = SWITCH_PENALTY if switched else 0
    return reduction - penalty
```

### Network Architecture

```
Input(12)
→ Linear(64, ReLU)
→ Linear(64, ReLU)
→ Linear(2)  # Q-values per action
```

### Training Environment

- Custom `gym.Env` wrapping SUMO via TraCI
- Experience replay buffer (50,000 transitions)
- Target network updated every 500 steps
- ε-greedy exploration: ε decays from 1.0 → 0.01

**Library:** Stable-Baselines3 (DQN)

**Note:** RL is NOT required for MVP. Only implement after Tier 1 and Tier 2 are verified.

---

## 8. Decision Logging

Every signal decision is logged with:

```json
{
  "timestamp": "2026-08-25T14:00:00Z",
  "intersection_id": "main_crossroads",
  "current_phase": "NS",
  "elapsed_green_sec": 35,
  "traffic_state": {
    "north": {"queue": 12, "count": 18, "speed": 15.3, "occupancy": 0.62},
    "south": {"queue": 5,  "count": 9,  "speed": 22.1, "occupancy": 0.35},
    "east":  {"queue": 3,  "count": 5,  "speed": 28.0, "occupancy": 0.20},
    "west":  {"queue": 2,  "count": 4,  "speed": 30.0, "occupancy": 0.18}
  },
  "predicted_state_5min": { ... },
  "recommended_phase": "NS",
  "recommended_green_sec": 62,
  "reason": "Northbound queue increased to 12 vehicles. Predicted congestion +5min is HIGH. Extending NS green from 45s to 62s (within max_green=90s).",
  "optimizer_version": "heuristic-v1.0"
}
```

---

## 9. Explanation Generation

The system generates natural-language explanations for every decision:

```python
def generate_explanation(decision: SignalDecision) -> str:
    dominant_dir = decision.dominant_direction
    queue = decision.traffic_state[dominant_dir].queue_length
    prediction = decision.predicted_state[dominant_dir].congestion_level
    prev_duration = decision.previous_green_duration
    new_duration = decision.recommended_green_duration

    return (
        f"{dominant_dir}bound queue length increased to {queue} vehicles "
        f"and predicted congestion for the next {decision.horizon_min} minutes "
        f"is {prediction}. The optimizer {'increased' if new_duration > prev_duration else 'decreased'} "
        f"{decision.phase} green duration from {prev_duration}s to {new_duration}s "
        f"while respecting the configured minimum ({decision.constraints.min_green}s) "
        f"and maximum ({decision.constraints.max_green}s) green constraints."
    )
```
