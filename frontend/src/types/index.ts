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
  decision: SignalDecision;
  source: string;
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

export interface FeatureImportance {
  feature: string;
  importance: number;
}

export interface RunMetrics {
  scenario: string;
  controller: string;
  seed: number;
  vehicles_completed: number;
  avg_waiting_time_sec: number;
  avg_queue_length: number;
  avg_speed_kmh: number;
}

type ControllerId = 'fixed' | 'fixed_tuned' | 'adaptive' | 'adaptive_ml';

export interface Benchmark {
  seeds: number[];
  results: Record<string, Record<ControllerId, RunMetrics> & {
    waiting_reduction_pct: { fixed: number; fixed_tuned: number };
  }>;
}

export const SCENARIO_NAMES: Record<string, string> = {
  low: 'Low traffic', balanced: 'Balanced', north_heavy: 'North-heavy', east_heavy: 'East-heavy',
  peak_hour: 'Peak hour', surge: 'Surge', uneven: 'Uneven',
};

export const CONTROLLER_NAMES: Record<string, string> = {
  fixed: 'Fixed timer, 45s green', fixed_tuned: 'Fixed timer, 10s green',
  adaptive: 'Adaptive', adaptive_ml: 'Adaptive with ML forecast',
};
