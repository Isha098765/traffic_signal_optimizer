import React from 'react';
import { IntersectionState } from '../types';
import { IntersectionVisualizer } from '../components/IntersectionVisualizer';
import { Car, Clock, Zap, AlertTriangle, TrendingUp } from 'lucide-react';

interface OverviewPageProps {
  state: IntersectionState;
}

export const OverviewPage: React.FC<OverviewPageProps> = ({ state }) => {
  const north = state.directions.NORTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0, average_speed_kmh: 0 };
  const south = state.directions.SOUTH || { vehicle_count: 0, queue_length: 0, congestion_score: 0, average_speed_kmh: 0 };
  const east  = state.directions.EAST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0, average_speed_kmh: 0 };
  const west  = state.directions.WEST  || { vehicle_count: 0, queue_length: 0, congestion_score: 0, average_speed_kmh: 0 };

  const totalVehicles = north.vehicle_count + south.vehicle_count + east.vehicle_count + west.vehicle_count;
  const totalQueue = north.queue_length + south.queue_length + east.queue_length + west.queue_length;
  const avgSpeed = ((north.average_speed_kmh + south.average_speed_kmh + east.average_speed_kmh + west.average_speed_kmh) / 4).toFixed(1);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Top Metric Cards */}
      <div className="grid-4">
        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(59, 130, 246, 0.15)', padding: '14px', borderRadius: '12px', color: 'var(--accent-blue)' }}>
            <Car size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Total Active Vehicles</div>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, fontFamily: 'var(--font-mono)' }}>{totalVehicles}</div>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(245, 158, 11, 0.15)', padding: '14px', borderRadius: '12px', color: 'var(--accent-amber)' }}>
            <Clock size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Queued Vehicles</div>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, fontFamily: 'var(--font-mono)' }}>{totalQueue}</div>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(16, 185, 129, 0.15)', padding: '14px', borderRadius: '12px', color: 'var(--accent-green)' }}>
            <Zap size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Average Speed</div>
            <div style={{ fontSize: '1.75rem', fontWeight: 700, fontFamily: 'var(--font-mono)' }}>{avgSpeed} <span style={{ fontSize: '0.9rem' }}>km/h</span></div>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ background: 'rgba(139, 92, 246, 0.15)', padding: '14px', borderRadius: '12px', color: 'var(--accent-purple)' }}>
            <TrendingUp size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Active Signal Phase</div>
            <div style={{ fontSize: '1.5rem', fontWeight: 700 }}>
              {state.active_green_sec > 0 ? `${state.current_phase} green` : 'Changing'}
            </div>
          </div>
        </div>
      </div>

      {/* Topology Visualizer + Direction Breakdown */}
      <div className="grid-2">
        <IntersectionVisualizer state={state} />

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600 }}>Directional Congestion Status</h3>

          {[
            { direction: 'North', ...north },
            { direction: 'South', ...south },
            { direction: 'East', ...east },
            { direction: 'West', ...west },
          ].map((d) => (
            <div key={d.direction} className="glass-card" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontWeight: 600 }}>{d.direction} Approach</span>
                <span className={`badge ${d.congestion_score > 60 ? 'badge-red' : d.congestion_score > 30 ? 'badge-amber' : 'badge-green'}`}>
                  {d.congestion_score}% Congestion
                </span>
              </div>
              
              <div style={{ background: 'rgba(255,255,255,0.06)', borderRadius: '6px', height: '8px', overflow: 'hidden' }}>
                <div style={{
                  width: `${d.congestion_score}%`,
                  height: '100%',
                  background: d.congestion_score > 60 ? 'var(--accent-red)' : d.congestion_score > 30 ? 'var(--accent-amber)' : 'var(--accent-green)',
                  transition: 'width 0.4s ease'
                }} />
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>
                <span>Count: {d.vehicle_count}</span>
                <span>Queue: {d.queue_length}</span>
                <span>Speed: {d.average_speed_kmh} km/h</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
