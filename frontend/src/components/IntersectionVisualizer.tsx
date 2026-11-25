import React, { useState } from 'react';
import { IntersectionState } from '../types';
import { Video, Layers, Eye } from 'lucide-react';

interface VisualizerProps {
  state: IntersectionState;
}

export const IntersectionVisualizer: React.FC<VisualizerProps> = ({ state }) => {
  const [viewMode, setViewMode] = useState<'schematic' | 'camera'>('camera');

  const isNSGreen = state.current_phase === 'NS';
  const isEWGreen = state.current_phase === 'EW';

  const north = state.directions.NORTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const south = state.directions.SOUTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const east  = state.directions.EAST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };
  const west  = state.directions.WEST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0 };

  return (
    <div className="glass-panel" style={{ padding: '20px', position: 'relative', overflow: 'hidden' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600 }}>Intersection Live Feed</h3>
          <div style={{ display: 'flex', background: 'rgba(255,255,255,0.06)', padding: '2px', borderRadius: '6px' }}>
            <button
              onClick={() => setViewMode('camera')}
              style={{
                padding: '4px 8px', borderRadius: '4px', border: 'none',
                background: viewMode === 'camera' ? 'var(--accent-blue)' : 'transparent',
                color: '#fff', fontSize: '0.75rem', fontWeight: 600, cursor: 'pointer',
                display: 'flex', alignItems: 'center', gap: '4px'
              }}
            >
              <Video size={12} /> Real Camera Feed
            </button>
            <button
              onClick={() => setViewMode('schematic')}
              style={{
                padding: '4px 8px', borderRadius: '4px', border: 'none',
                background: viewMode === 'schematic' ? 'var(--accent-blue)' : 'transparent',
                color: '#fff', fontSize: '0.75rem', fontWeight: 600, cursor: 'pointer',
                display: 'flex', alignItems: 'center', gap: '4px'
              }}
            >
              <Layers size={12} /> SVG Topology
            </button>
          </div>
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

      {viewMode === 'camera' ? (
        <div style={{
          width: '100%',
          height: '340px',
          borderRadius: '12px',
          backgroundImage: 'url("/traffic_cam_feed.png")',
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          position: 'relative',
          border: '1px solid rgba(255,255,255,0.15)',
          overflow: 'hidden'
        }}>
          {/* Active Overlay Labels */}
          <div style={{ position: 'absolute', top: '10px', left: '10px' }} className="badge badge-green">
            <Eye size={12} /> CAM-01 • AI YOLOv8 PERCEPTION LIVE
          </div>

          {/* North Approach Box */}
          <div style={{
            position: 'absolute', top: '20px', left: '40%',
            background: 'rgba(0,0,0,0.75)', border: '1px solid var(--accent-blue)',
            padding: '4px 10px', borderRadius: '6px', fontSize: '0.75rem', color: '#fff'
          }}>
            NORTH: Q={north.queue_length} ({north.congestion_score}%)
          </div>

          {/* South Approach Box */}
          <div style={{
            position: 'absolute', bottom: '20px', left: '40%',
            background: 'rgba(0,0,0,0.75)', border: '1px solid var(--accent-blue)',
            padding: '4px 10px', borderRadius: '6px', fontSize: '0.75rem', color: '#fff'
          }}>
            SOUTH: Q={south.queue_length} ({south.congestion_score}%)
          </div>

          {/* West Approach Box */}
          <div style={{
            position: 'absolute', top: '45%', left: '15px',
            background: 'rgba(0,0,0,0.75)', border: '1px solid var(--accent-amber)',
            padding: '4px 10px', borderRadius: '6px', fontSize: '0.75rem', color: '#fff'
          }}>
            WEST: Q={west.queue_length}
          </div>

          {/* East Approach Box */}
          <div style={{
            position: 'absolute', top: '45%', right: '15px',
            background: 'rgba(0,0,0,0.75)', border: '1px solid var(--accent-amber)',
            padding: '4px 10px', borderRadius: '6px', fontSize: '0.75rem', color: '#fff'
          }}>
            EAST: Q={east.queue_length}
          </div>
        </div>
      ) : (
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
      )}

      <div style={{ marginTop: '16px', display: 'flex', justifyContent: 'space-around', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
        <div>Active Green: <span style={{ color: '#fff', fontFamily: 'var(--font-mono)' }}>{Math.round(state.active_green_sec)}s</span></div>
        <div>Total Queue: <span style={{ color: '#fff', fontFamily: 'var(--font-mono)' }}>{north.queue_length + south.queue_length + east.queue_length + west.queue_length} veh</span></div>
      </div>
    </div>
  );
};
