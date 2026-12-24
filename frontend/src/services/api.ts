import { IntersectionState, CongestionPrediction, Benchmark, FeatureImportance, RunMetrics } from '../types';

const API_BASE = '/api/v1';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(API_BASE + path, options);
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(typeof body?.detail === 'string' ? body.detail : `Request failed (${res.status})`);
  }
  return res.json();
}

export const fetchIntersectionState = () => request<IntersectionState>('/intersections/main/state');
export const fetchPredictions = () => request<CongestionPrediction[]>('/predictions');
export const fetchFeatureImportance = () =>
  request<{ features: FeatureImportance[] }>('/predictions/feature-importance');
export const fetchBenchmark = () => request<Benchmark>('/experiments/benchmark');
export const runSimulation = (scenario: string, controller: string, seed: number) =>
  request<RunMetrics>('/simulation/run', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ scenario, controller, seed }),
  });
