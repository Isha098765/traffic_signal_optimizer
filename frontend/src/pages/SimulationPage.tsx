import React, { useState } from 'react';
import { runSimulation } from '../services/api';
import { CONTROLLER_NAMES, RunMetrics, SCENARIO_NAMES } from '../types';

const field = {
  display: 'block', width: '100%', marginTop: '8px', padding: '12px', borderRadius: '8px',
  background: 'var(--bg-secondary)', border: '1px solid var(--border-color)', color: '#fff', font: 'inherit',
};

export const SimulationPage: React.FC = () => {
  const [scenario, setScenario] = useState('north_heavy');
  const [controller, setController] = useState('adaptive');
  const [seed, setSeed] = useState(42);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState('');
  const [runs, setRuns] = useState<RunMetrics[]>([]);

  const handleRun = async (event: React.FormEvent) => {
    event.preventDefault();
    setRunning(true);
    setError('');
    try {
      const result = await runSimulation(scenario, controller, seed);
      setRuns((previous) => [result, ...previous].slice(0, 8));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <form className="glass-panel" style={{ padding: '24px' }} onSubmit={handleRun}>
        <h2 style={{ fontSize: '1.1rem', marginBottom: '8px' }}>Run a SUMO simulation</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '20px' }}>
          Simulates one hour of traffic. Use the same seed to compare controllers on the same arrivals.
        </p>
        <div className="grid-3">
          <label>Scenario
            <select style={field} value={scenario} onChange={(e) => setScenario(e.target.value)}>
              {Object.entries(SCENARIO_NAMES).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
            </select>
          </label>
          <label>Controller
            <select style={field} value={controller} onChange={(e) => setController(e.target.value)}>
              {Object.entries(CONTROLLER_NAMES).map(([id, name]) => <option key={id} value={id}>{name}</option>)}
            </select>
          </label>
          <label>Seed
            <input style={field} type="number" min={0} max={1000000} required value={seed}
              onChange={(e) => setSeed(Number(e.target.value))} />
          </label>
        </div>
        <button disabled={running} style={{
          marginTop: '20px', padding: '12px 28px', borderRadius: '8px', border: 'none',
          background: '#1d4ed8', color: '#fff', font: 'inherit', fontWeight: 600, cursor: 'pointer',
        }}>
          {running ? 'Running...' : 'Run simulation'}
        </button>
        {error && <p role="alert" style={{ marginTop: '16px', color: '#fca5a5' }}>{error}</p>}
      </form>

      {runs.length > 0 && (
        <div className="glass-panel" style={{ padding: '24px', overflowX: 'auto' }}>
          <h2 style={{ fontSize: '1.1rem', marginBottom: '12px' }}>Your runs</h2>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead><tr>{['Scenario', 'Controller', 'Seed', 'Avg wait', 'Avg queue', 'Avg speed', 'Vehicles'].map((h) =>
              <th key={h} style={{ padding: '10px' }}>{h}</th>)}</tr></thead>
            <tbody>
              {runs.map((r, i) => (
                <tr key={runs.length - i} style={{ borderTop: '1px solid var(--border-color)' }}>
                  {[SCENARIO_NAMES[r.scenario], CONTROLLER_NAMES[r.controller], r.seed, `${r.avg_waiting_time_sec}s`,
                    r.avg_queue_length, `${r.avg_speed_kmh} km/h`, r.vehicles_completed].map((v, j) =>
                    <td key={j} style={{ padding: '10px' }}>{v}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
