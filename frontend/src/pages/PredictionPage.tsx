import React from 'react';
import { CongestionPrediction } from '../types';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, LineChart, Line, Legend } from 'recharts';

interface PredictionPageProps {
  predictions: CongestionPrediction[];
}

export const PredictionPage: React.FC<PredictionPageProps> = ({ predictions }) => {
  const shapData = [
    { feature: 'Vehicle Count', importance: 83.8 },
    { feature: 'Current Score', importance: 3.6 },
    { feature: 'Occupancy', importance: 3.5 },
    { feature: 'Waiting Time', importance: 3.2 },
    { feature: 'Queue Length', importance: 2.9 },
    { feature: 'Avg Speed', importance: 2.9 },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '6px' }}>Multi-Horizon Congestion Forecasting (+5m, +10m, +15m)</h3>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '20px' }}>
          XGBoost / Random Forest trained prediction pipelines forecasting future congestion levels per approach.
        </p>

        <div style={{ height: '320px', width: '100%' }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={predictions} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="direction" stroke="#9ca3af" />
              <YAxis domain={[0, 100]} stroke="#9ca3af" />
              <Tooltip contentStyle={{ background: '#121824', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }} />
              <Legend />
              <Bar dataKey="current_score" name="Current Score" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="forecast_5min" name="+5 Min Forecast" fill="#f59e0b" radius={[4, 4, 0, 0]} />
              <Bar dataKey="forecast_10min" name="+10 Min Forecast" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="forecast_15min" name="+15 Min Forecast" fill="#ef4444" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid-2">
        <div className="glass-panel" style={{ padding: '20px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px' }}>SHAP Feature Importance Analysis</h3>
          <div style={{ height: '260px', width: '100%' }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={shapData} layout="vertical" margin={{ top: 5, right: 30, left: 40, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis type="number" stroke="#9ca3af" unit="%" />
                <YAxis type="category" dataKey="feature" stroke="#9ca3af" fontSize={12} />
                <Tooltip contentStyle={{ background: '#121824', border: '1px solid rgba(255,255,255,0.1)' }} />
                <Bar dataKey="importance" fill="#10b981" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600 }}>Risk Assessment Breakdown</h3>
          {predictions.map((p) => (
            <div key={p.direction} className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ fontWeight: 600 }}>{p.direction} Approach</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>+5m Forecast: {p.forecast_5min}/100</div>
              </div>
              <span className={`badge ${p.risk_level === 'SEVERE' ? 'badge-red' : p.risk_level === 'HIGH' ? 'badge-amber' : 'badge-green'}`}>
                {p.risk_level} RISK
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
