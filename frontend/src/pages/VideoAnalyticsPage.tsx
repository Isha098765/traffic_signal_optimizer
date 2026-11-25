import React, { useState } from 'react';
import { Video, Eye, Play, Pause, Film } from 'lucide-react';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, BarChart, Bar, XAxis, YAxis } from 'recharts';
import { TrafficCanvasPlayer } from '../components/TrafficCanvasPlayer';

export const VideoAnalyticsPage: React.FC = () => {
  const [activeView, setActiveView] = useState<'camera' | 'simulation_video'>('simulation_video');

  const classData = [
    { name: 'Cars', value: 142, color: '#3b82f6' },
    { name: 'Motorcycles', value: 38, color: '#f59e0b' },
    { name: 'Busses', value: 14, color: '#ef4444' },
    { name: 'Trucks', value: 18, color: '#8b5cf6' },
  ];

  const speedDistribution = [
    { speed: '0-10 km/h', count: 28 },
    { speed: '10-20 km/h', count: 45 },
    { speed: '20-30 km/h', count: 82 },
    { speed: '30-40 km/h', count: 34 },
    { speed: '40+ km/h', count: 11 },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header & View Selector */}
      <div className="glass-panel" style={{ padding: '20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Video color="var(--accent-blue)" size={22} /> AI Traffic Video Simulation & Computer Vision Engine
          </h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            Vehicles moving across 4-way traffic square synced with signal phase timing and project telemetry.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '8px', background: 'rgba(255,255,255,0.06)', padding: '4px', borderRadius: '8px' }}>
          <button
            onClick={() => setActiveView('simulation_video')}
            style={{
              padding: '6px 14px', borderRadius: '6px', border: 'none',
              background: activeView === 'simulation_video' ? 'var(--accent-blue)' : 'transparent',
              color: '#fff', fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px'
            }}
          >
            <Film size={14} /> 15s AI Traffic Video Engine
          </button>
          <button
            onClick={() => setActiveView('camera')}
            style={{
              padding: '6px 14px', borderRadius: '6px', border: 'none',
              background: activeView === 'camera' ? 'var(--accent-blue)' : 'transparent',
              color: '#fff', fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px'
            }}
          >
            <Eye size={14} /> CCTV Camera Feed View
          </button>
        </div>
      </div>

      {/* Main Video View Container */}
      <div className="glass-panel" style={{ padding: '20px' }}>
        {activeView === 'simulation_video' ? (
          <TrafficCanvasPlayer nsGreen={true} ewGreen={false} activeGreenSec={32.0} />
        ) : (
          <div style={{
            width: '100%',
            height: '420px',
            borderRadius: '12px',
            backgroundImage: 'url("/traffic_cam_feed.png")',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            position: 'relative',
            border: '1px solid rgba(255,255,255,0.15)',
            boxShadow: 'inset 0 0 50px rgba(0,0,0,0.8)'
          }}>
            <div style={{ position: 'absolute', top: '14px', left: '16px' }} className="badge badge-green">
              <Eye size={14} /> LIVE CCTV FEED • CAM-01 OVERHEAD CORRIDOR
            </div>
          </div>
        )}
      </div>

      {/* Analytics Breakdown */}
      <div className="grid-2">
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px' }}>Vehicle Class Distribution</h3>
          <div style={{ height: '220px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={classData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={75} label>
                  {classData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{ background: '#121824', border: '1px solid rgba(255,255,255,0.1)' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px' }}>Speed Profile Histogram</h3>
          <div style={{ height: '220px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={speedDistribution}>
                <XAxis dataKey="speed" stroke="#9ca3af" fontSize={11} />
                <YAxis stroke="#9ca3af" fontSize={11} />
                <Tooltip contentStyle={{ background: '#121824', border: '1px solid rgba(255,255,255,0.1)' }} />
                <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
