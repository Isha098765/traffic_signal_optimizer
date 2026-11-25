import React from 'react';
import { IntersectionState } from '../types';
import { Layers, CheckCircle2, ShieldAlert, Cpu } from 'lucide-react';

interface OptimizationPageProps {
  state: IntersectionState;
}

export const OptimizationPage: React.FC<OptimizationPageProps> = ({ state }) => {
  const d = state.decision || {
    ns_priority_score: 0.64,
    ew_priority_score: 0.28,
    recommended_phase: 'NS',
    recommended_green_sec: 45,
    reason: 'High pressure on North approach queue. Extended NS green.',
    expected_queue_reduction: 12.0,
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <div>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Adaptive Signal Heuristic & Priority Optimizer</h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              Computes continuous priority scores for NS vs EW phases based on queue lengths, waiting times, and ML forecasts.
            </p>
          </div>
          <div className="badge badge-green">
            <Cpu size={14} /> AI OPTIMIZER ACTIVE
          </div>
        </div>

        <div className="grid-2" style={{ marginTop: '20px' }}>
          <div className="glass-card" style={{ borderLeft: d.recommended_phase === 'NS' ? '4px solid var(--accent-green)' : '1px solid rgba(255,255,255,0.06)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontWeight: 600 }}>North-South (NS) Phase Priority</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent-blue)' }}>{(d.ns_priority_score * 100).toFixed(1)} pts</span>
            </div>
            <div style={{ background: 'rgba(255,255,255,0.06)', borderRadius: '6px', height: '10px' }}>
              <div style={{ width: `${d.ns_priority_score * 100}%`, height: '100%', background: 'var(--accent-blue)', borderRadius: '6px' }} />
            </div>
          </div>

          <div className="glass-card" style={{ borderLeft: d.recommended_phase === 'EW' ? '4px solid var(--accent-green)' : '1px solid rgba(255,255,255,0.06)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
              <span style={{ fontWeight: 600 }}>East-West (EW) Phase Priority</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent-amber)' }}>{(d.ew_priority_score * 100).toFixed(1)} pts</span>
            </div>
            <div style={{ background: 'rgba(255,255,255,0.06)', borderRadius: '6px', height: '10px' }}>
              <div style={{ width: `${d.ew_priority_score * 100}%`, height: '100%', background: 'var(--accent-amber)', borderRadius: '6px' }} />
            </div>
          </div>
        </div>
      </div>

      {/* Decision Rationale Audit */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <CheckCircle2 color="var(--accent-green)" size={20} /> Latest AI Decision Explanation
        </h3>

        <div className="glass-card" style={{ background: 'rgba(16, 185, 129, 0.05)', border: '1px solid rgba(16, 185, 129, 0.2)', padding: '20px' }}>
          <div style={{ fontSize: '1.05rem', fontWeight: 600, marginBottom: '8px', color: '#fff' }}>
            Recommendation: Set {d.recommended_phase} Green for {Math.round(d.recommended_green_sec)} seconds
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: '1.5', fontFamily: 'var(--font-mono)' }}>
            {d.reason}
          </p>
          <div style={{ marginTop: '14px', fontSize: '0.85rem', color: 'var(--accent-green)' }}>
            Expected Queue Reduction: ~{Math.round(d.expected_queue_reduction)} vehicles cleared
          </div>
        </div>
      </div>
    </div>
  );
};
