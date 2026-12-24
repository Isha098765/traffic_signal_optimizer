import React from 'react';
import { IntersectionState } from '../types';

interface VisualizerProps {
  state: IntersectionState;
}

export const IntersectionVisualizer: React.FC<VisualizerProps> = ({ state }) => {
  const isNSGreen = state.current_phase === 'NS' && state.active_green_sec > 0;
  const isEWGreen = state.current_phase === 'EW' && state.active_green_sec > 0;

  const north = state.directions.NORTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const south = state.directions.SOUTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const east  = state.directions.EAST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const west  = state.directions.WEST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };

  return (
    <div className="glass-panel" style={{ padding: '20px', position: 'relative', overflow: 'hidden' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600 }}>Intersection</h3>
        </div>

        <div style={{ display: 'flex', gap: '12px' }}>
          <div className={`badge ${isNSGreen ? 'badge-green' : 'badge-red'}`}>
            NS: {isNSGreen ? 'GREEN' : 'RED'}
          </div>
          <div className={`badge ${isEWGreen ? 'badge-green' : 'badge-red'}`}>
            EW: {isEWGreen ? 'GREEN' : 'RED'}
          </div>
        </div>
      </div>

        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <svg width="340" height="340" viewBox="0 0 400 400" style={{ background: '#070a0f', borderRadius: '16px', border: '1px solid var(--border-color)' }}>
            <rect x="150" y="0" width="100" height="400" fill="#1e293b" />
            <rect x="0" y="150" width="400" height="100" fill="#1e293b" />

            <line x1="200" y1="0" x2="200" y2="150" stroke="#f59e0b" strokeWidth="3" strokeDasharray="10 10" />
            <line x1="200" y1="250" x2="200" y2="400" stroke="#f59e0b" strokeWidth="3" strokeDasharray="10 10" />
            <line x1="0" y1="200" x2="150" y2="200" stroke="#f59e0b" strokeWidth="3" strokeDasharray="10 10" />
            <line x1="250" y1="200" x2="400" y2="200" stroke="#f59e0b" strokeWidth="3" strokeDasharray="10 10" />

            <rect x="150" y="150" width="100" height="100" fill="#0f172a" stroke="#334155" strokeWidth="2" />

            <circle cx="170" cy="130" r="10" fill={isNSGreen ? '#10b981' : '#ef4444'} />
            <circle cx="230" cy="270" r="10" fill={isNSGreen ? '#10b981' : '#ef4444'} />
            <circle cx="270" cy="170" r="10" fill={isEWGreen ? '#10b981' : '#ef4444'} />
            <circle cx="130" cy="230" r="10" fill={isEWGreen ? '#10b981' : '#ef4444'} />

            <text x="200" y="30" fill="#f3f4f6" textAnchor="middle" fontSize="12" fontWeight="bold">NORTH</text>
            <text x="200" y="370" fill="#f3f4f6" textAnchor="middle" fontSize="12" fontWeight="bold">SOUTH</text>
            <text x="340" y="195" fill="#f3f4f6" textAnchor="middle" fontSize="12" fontWeight="bold">EAST</text>
            <text x="60" y="195" fill="#f3f4f6" textAnchor="middle" fontSize="12" fontWeight="bold">WEST</text>
          </svg>
        </div>

      <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'space-around', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
        <div>Active Green: <span style={{ color: '#fff', fontFamily: 'var(--font-mono)' }}>{Math.round(state.active_green_sec)}s</span></div>
        <div>Total Queue: <span style={{ color: '#fff', fontFamily: 'var(--font-mono)' }}>{north.queue_length + south.queue_length + east.queue_length + west.queue_length} veh</span></div>
      </div>
    </div>
  );
};
