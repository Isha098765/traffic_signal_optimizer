import React, { useEffect, useState } from 'react';
import { fetchBenchmark } from '../services/api';
import { Benchmark, SCENARIO_NAMES } from '../types';

const cell = { padding: '12px 16px' };
const number = { ...cell, fontFamily: 'var(--font-mono)' };

const Change: React.FC<{ pct: number }> = ({ pct }) => (
  <span className={`badge ${pct > 0 ? 'badge-green' : 'badge-amber'}`}>
    {Math.abs(pct)}% {pct > 0 ? 'less' : 'more'}
  </span>
);

export const ExperimentsPage: React.FC = () => {
  const [data, setData] = useState<Benchmark | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchBenchmark().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <p role="alert">Could not load results: {error}</p>;
  if (!data) return <p>Loading results...</p>;

  return (
    <div className="glass-panel" style={{ padding: '24px' }}>
      <h2 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>Average waiting time per vehicle</h2>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '20px' }}>
        Measured in SUMO, averaged over {data.seeds.length} runs with different arrival times.
      </p>
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
          <thead>
            <tr style={{ textAlign: 'left', borderBottom: '1px solid var(--border-color)' }}>
              {['Scenario', '45s timer', '10s timer', 'Adaptive', 'Adaptive + ML', 'Adaptive vs 45s', 'Adaptive vs 10s'].map((h) => (
                <th key={h} style={cell}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Object.entries(data.results).map(([id, r]) => (
              <tr key={id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                <td style={cell}>{SCENARIO_NAMES[id]}</td>
                <td style={number}>{r.fixed.avg_waiting_time_sec}s</td>
                <td style={number}>{r.fixed_tuned.avg_waiting_time_sec}s</td>
                <td style={number}>{r.adaptive.avg_waiting_time_sec}s</td>
                <td style={number}>{r.adaptive_ml.avg_waiting_time_sec}s</td>
                <td style={cell}><Change pct={r.waiting_reduction_pct.fixed} /></td>
                <td style={cell}><Change pct={r.waiting_reduction_pct.fixed_tuned} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
