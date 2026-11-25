export interface DirectionMetric {
  direction: 'NORTH' | 'SOUTH' | 'EAST' | 'WEST';
  vehicle_count: number;
  queue_length: number;
  average_speed_kmh: number;
  occupancy: number;
  density_veh_km: number;
  congestion_score: number;
  predicted_score_5min: number;
}

export interface IntersectionState {
  sim_time: number;
  current_phase: 'NS' | 'EW';
  active_green_sec: number;
  directions: Record<string, DirectionMetric>;
  decision?: SignalDecision;
}

export interface SignalDecision {
  sim_time: number;
  current_phase: string;
  recommended_phase: string;
  recommended_green_sec: number;
  next_phase: string;
  reason: string;
  expected_queue_reduction: number;
  switched: boolean;
  ns_priority_score: number;
  ew_priority_score: number;
  optimizer_version?: string;
}

export interface CongestionPrediction {
  direction: string;
  current_score: number;
  forecast_5min: number;
  forecast_10min: number;
  forecast_15min: number;
  risk_level: 'LOW' | 'MODERATE' | 'HIGH' | 'SEVERE';
}

export interface BenchmarkComparison {
  scenario: string;
  fixed: {
    avg_waiting_time_sec: number;
    avg_queue_length: number;
    throughput: number;
    avg_speed_kmh: number;
    total_stops: number;
  };
  adaptive: {
    avg_waiting_time_sec: number;
    avg_queue_length: number;
    throughput: number;
    avg_speed_kmh: number;
    total_stops: number;
  };
  improvement_waiting_time_pct: number;
  improvement_queue_length_pct: number;
}
