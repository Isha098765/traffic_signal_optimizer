# API REFERENCE

**Project:** Intelligent Traffic Congestion Prediction and Adaptive Traffic Signal Optimization  
**Base URL:** `http://localhost:8000`  
**Version:** v1  

---

## Authentication

MVP: None (open API for local use).  
Future: API key via `X-API-Key` header.

---

## Endpoints

### Health

#### `GET /api/health`

Returns system health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-08-25T14:00:00Z",
  "services": {
    "database": "connected",
    "ml_models": "loaded",
    "sumo": "available"
  }
}
```

---

### Intersection

#### `GET /api/intersection`

Returns intersection configuration.

**Response:**
```json
{
  "id": "main_crossroads",
  "name": "Main Crossroads",
  "directions": ["NORTH", "SOUTH", "EAST", "WEST"],
  "phases": [
    {"id": "NS", "name": "North/South Green", "lanes_green": ["NORTH", "SOUTH"]},
    {"id": "EW", "name": "East/West Green",   "lanes_green": ["EAST",  "WEST"]}
  ],
  "constraints": {
    "min_green_sec": 10,
    "max_green_sec": 90,
    "yellow_sec": 3,
    "all_red_sec": 2
  }
}
```

---

### Traffic State

#### `GET /api/traffic/current`

Returns current traffic state per direction.

**Response:**
```json
{
  "timestamp": "2026-08-25T14:00:00Z",
  "source": "sumo",
  "directions": {
    "NORTH": {
      "vehicle_count": 18,
      "car_count": 13,
      "motorcycle_count": 3,
      "bus_count": 1,
      "truck_count": 1,
      "average_speed_kmh": 15.3,
      "stopped_count": 8,
      "queue_length": 12,
      "occupancy": 0.62,
      "density_veh_km": 45.0
    },
    "SOUTH": { "..." : "..." },
    "EAST":  { "..." : "..." },
    "WEST":  { "..." : "..." }
  }
}
```

#### `GET /api/traffic/history`

**Query params:** `direction`, `window_sec`, `limit`, `from`, `to`

Returns historical traffic observations from database.

---

### Vehicles

#### `GET /api/vehicles`

**Query params:** `limit`, `direction`, `active_only`

Returns tracked vehicle records.

**Response:**
```json
{
  "total": 47,
  "vehicles": [
    {
      "track_id": 1042,
      "class": "car",
      "direction": "NORTH",
      "speed_kmh": 12.5,
      "position": {"x": 150.2, "y": 80.1},
      "first_seen": "2026-08-25T13:55:00Z",
      "last_seen": "2026-08-25T14:00:00Z",
      "is_stopped": true
    }
  ]
}
```

---

### Congestion

#### `GET /api/congestion/current`

Returns current congestion estimation per direction.

**Response:**
```json
{
  "timestamp": "2026-08-25T14:00:00Z",
  "directions": {
    "NORTH": {
      "congestion_score": 74.2,
      "congestion_level": "HIGH",
      "score_components": {
        "density_contribution": 28.1,
        "queue_contribution": 22.4,
        "speed_contribution": 18.3,
        "occupancy_contribution": 5.4
      }
    }
  }
}
```

#### `GET /api/congestion/prediction`

Returns ML congestion predictions.

**Response:**
```json
{
  "predicted_at": "2026-08-25T14:00:00Z",
  "model_used": "xgboost_h5_v1",
  "directions": {
    "NORTH": {
      "current":   {"score": 74.2, "level": "HIGH"},
      "plus_5min": {"score": 81.3, "level": "SEVERE"},
      "plus_10min":{"score": 79.1, "level": "HIGH"},
      "plus_15min":{"score": 65.0, "level": "HIGH"}
    }
  }
}
```

---

### Signal

#### `GET /api/signal/current`

Returns current signal state.

**Response:**
```json
{
  "timestamp": "2026-08-25T14:00:00Z",
  "current_phase": "NS",
  "phase_started_at": "2026-08-25T13:59:30Z",
  "elapsed_sec": 30,
  "remaining_sec": 15,
  "next_phase": "EW",
  "controller_type": "adaptive"
}
```

#### `POST /api/signal/optimize`

Request a signal optimization decision.

**Request:**
```json
{
  "use_prediction": true
}
```

**Response:**
```json
{
  "timestamp": "2026-08-25T14:00:00Z",
  "recommended_phase": "NS",
  "recommended_green_sec": 62,
  "next_phase": "EW",
  "reason": "Northbound queue increased to 12 vehicles and predicted congestion for the next 5 minutes is HIGH. The optimizer increased NS green from 45s to 62s within configured constraints.",
  "expected_queue_reduction": 4,
  "optimizer_version": "heuristic-v1.0"
}
```

---

### Simulation

#### `POST /api/simulation/run`

Start a simulation run (async).

**Request:**
```json
{
  "scenario": "north_heavy",
  "controller": "adaptive",
  "seed": 42,
  "duration_sec": 3600
}
```

**Response:**
```json
{
  "run_id": "sim-20260825-001",
  "status": "queued",
  "estimated_duration_sec": 120
}
```

#### `GET /api/simulation/results`

**Query params:** `scenario`, `controller`, `seed`

Returns simulation metric results.

**Response:**
```json
{
  "run_id": "sim-20260825-001",
  "scenario": "north_heavy",
  "controller": "adaptive",
  "status": "completed",
  "metrics": {
    "avg_waiting_time_sec": 38.2,
    "total_waiting_time_sec": 19100,
    "avg_travel_time_sec": 145.3,
    "max_queue_length": 28,
    "avg_queue_length": 12.4,
    "throughput_vehicles": 500,
    "avg_stops_per_vehicle": 1.3,
    "avg_speed_kmh": 21.5
  }
}
```

---

### Experiments

#### `GET /api/experiments`

Lists all experiment records.

#### `GET /api/experiments/{id}`

Returns full experiment results including comparison between fixed and adaptive controllers.

**Response includes:**
```json
{
  "id": "exp-001",
  "name": "Balanced traffic comparison",
  "scenarios_tested": ["balanced"],
  "seeds": [42, 123, 456],
  "comparison": {
    "balanced": {
      "fixed": {
        "avg_waiting_time_sec": 62.1,
        "avg_queue_length": 18.3
      },
      "adaptive": {
        "avg_waiting_time_sec": 38.2,
        "avg_queue_length": 11.7
      },
      "improvement": {
        "waiting_time_pct": 38.5,
        "queue_length_pct": 36.1
      }
    }
  }
}
```

---

## Error Responses

All errors follow this schema:

```json
{
  "error": "SimulationNotFound",
  "message": "No simulation run found with id 'sim-999'",
  "timestamp": "2026-08-25T14:00:00Z"
}
```

| HTTP Code | Meaning |
|-----------|---------|
| 400 | Bad request / validation error |
| 404 | Resource not found |
| 409 | Conflict (e.g., simulation already running) |
| 500 | Internal server error |
| 503 | Service unavailable (SUMO not connected) |
