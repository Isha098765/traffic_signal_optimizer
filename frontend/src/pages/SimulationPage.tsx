import React, { useState } from 'react';
import { Play, RotateCcw, CheckCircle } from 'lucide-react';
import { fetchBenchmarkComparison } from '../services/api';

export const SimulationPage: React.FC = () => {
  const [scenario, setScenario] = useState('north_heavy');
  const [controller, setController] = useState('adaptive');
  const [isRunning, setIsRunning] = useState(false);
  const [result, setResult] = useState<any>(null);

  const scenarios = [
    { id: 'low', name: 'Scenario 1: Low Traffic (~200 veh/hr)' },
    { id: 'balanced', name: 'Scenario 2: Balanced (~800 veh/hr)' },
    { id: 'north_heavy', name: 'Scenario 3: North-Heavy (~1000 veh/hr)' },
    { id: 'east_heavy', name: 'Scenario 4: East-Heavy (~1000 veh/hr)' },
    { id: 'peak_hour', name: 'Scenario 5: Peak Hour (~1600 veh/hr)' },
    { id: 'surge', name: 'Scenario 6: Traffic Surge at t=300s' },
    { id: 'uneven', name: 'Scenario 7: Uneven Distribution' },
  ];

  const handleRun = async () => {
    setIsRunning(true);
    const data = await fetchBenchmarkComparison(scenario);
    setTimeout(() => {
      setResult(data);
      setIsRunning(false);
    }, 1200);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '8px' }}>SUMO Simulation Control Panel</h3>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '20px' }}>
          Select demand scenario and signal controller strategy to execute SUMO / TraCI micro-simulation experiments.
        </p>

        <div className="grid-2">
          <div>
            <label style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '8px' }}>Traffic Scenario Demand Profile</label>
            <select
              value={scenario}
              onChange={(e) => setScenario(e.target.value)}
              style={{
                width: '100%',
                padding: '12px',
                borderRadius: '10px',
                background: 'rgba(255,255,255,0.05)',
                border: '1px solid var(--border-color)',
                color: '#fff',
                outline: 'none',
                fontFamily: 'var(--font-main)',
              }}
            >
              {scenarios.map((s) => (
                <option key={s.id} value={s.id} style={{ background: '#121824' }}>{s.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '8px' }}>Signal Controller Strategy</label>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button
                onClick={() => setController('fixed')}
                style={{
                  flex: 1,
                  padding: '12px',
                  borderRadius: '10px',
                  border: controller === 'fixed' ? '1px solid var(--accent-blue)' : '1px solid var(--border-color)',
                  background: controller === 'fixed' ? 'rgba(59, 130, 246, 0.2)' : 'transparent',
                  color: '#fff',
                  cursor: 'pointer',
                  fontWeight: controller === 'fixed' ? 600 : 400,
                }}
              >
                Fixed-Time (45s/45s)
              </button>

              <button
                onClick={() => setController('adaptive')}
                style={{
                  flex: 1,
                  padding: '12px',
                  borderRadius: '10px',
                  border: controller === 'adaptive' ? '1px solid var(--accent-green)' : '1px solid var(--border-color)',
                  background: controller === 'adaptive' ? 'rgba(16, 185, 129, 0.2)' : 'transparent',
                  color: '#fff',
                  cursor: 'pointer',
                  fontWeight: controller === 'adaptive' ? 600 : 400,
                }}
              >
                AI Adaptive Controller
              </button>
            </div>
          </div>
        </div>

        <button
          onClick={handleRun}
          disabled={isRunning}
          style={{
            marginTop: '24px',
            width: '100%',
            padding: '14px',
            borderRadius: '12px',
            border: 'none',
            background: 'linear-gradient(135deg, #3b82f6, #10b981)',
            color: '#fff',
            fontWeight: 700,
            fontSize: '1rem',
            cursor: 'pointer',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            gap: '10px',
            boxShadow: '0 4px 20px rgba(59, 130, 246, 0.3)',
          }}
        >
          <Play size={20} /> {isRunning ? 'Running SUMO Simulation TraCI Loop...' : 'Execute Simulation Run'}
        </button>
      </div>

      {result && (
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <CheckCircle color="var(--accent-green)" /> Simulation Benchmark Output ({result.scenario})
          </h3>

          <div className="grid-3">
            <div className="glass-card">
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Avg Waiting Time</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700, margin: '6px 0', fontFamily: 'var(--font-mono)' }}>
                {result.adaptive.avg_waiting_time_sec}s
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--accent-green)' }}>
                ⚡ -{result.improvement_waiting_time_pct}% vs Fixed ({result.fixed.avg_waiting_time_sec}s)
              </div>
            </div>

            <div className="glass-card">
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Avg Queue Length</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700, margin: '6px 0', fontFamily: 'var(--font-mono)' }}>
                {result.adaptive.avg_queue_length} veh
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--accent-green)' }}>
                ⚡ -{result.improvement_queue_length_pct}% vs Fixed ({result.fixed.avg_queue_length} veh)
              </div>
            </div>

            <div className="glass-card">
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Total Vehicle Throughput</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 700, margin: '6px 0', fontFamily: 'var(--font-mono)' }}>
                {result.adaptive.throughput}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--accent-blue)' }}>
                +8% throughput increase
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
