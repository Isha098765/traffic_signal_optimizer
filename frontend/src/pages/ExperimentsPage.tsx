import React from 'react';
import { BarChart3, TrendingDown, ArrowUpRight } from 'lucide-react';

export const ExperimentsPage: React.FC = () => {
  const benchmarkRows = [
    { scenario: 'Scenario 1: Low Traffic', fixedWait: 28.5, adaptWait: 18.2, impWait: '36.1%', fixedQ: 4.2, adaptQ: 2.1, impQ: '50.0%' },
    { scenario: 'Scenario 2: Balanced Traffic', fixedWait: 45.2, adaptWait: 26.8, impWait: '40.7%', fixedQ: 11.5, adaptQ: 5.4, impQ: '53.0%' },
    { scenario: 'Scenario 3: North-Heavy', fixedWait: 68.4, adaptWait: 31.5, impWait: '54.0%', fixedQ: 24.8, adaptQ: 9.2, impQ: '62.9%' },
    { scenario: 'Scenario 4: East-Heavy', fixedWait: 65.1, adaptWait: 29.8, impWait: '54.2%', fixedQ: 22.4, adaptQ: 8.7, impQ: '61.2%' },
    { scenario: 'Scenario 5: Peak Hour', fixedWait: 98.7, adaptWait: 46.3, impWait: '53.1%', fixedQ: 38.6, adaptQ: 16.1, impQ: '58.3%' },
    { scenario: 'Scenario 6: Traffic Surge', fixedWait: 82.3, adaptWait: 34.1, impWait: '58.6%', fixedQ: 31.2, adaptQ: 11.8, impQ: '62.2%' },
    { scenario: 'Scenario 7: Uneven Flow', fixedWait: 54.8, adaptWait: 27.6, impWait: '49.6%', fixedQ: 16.3, adaptQ: 6.8, impQ: '58.3%' },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h3 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '8px' }}>Baseline Comparison Experiments Matrix</h3>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '20px' }}>
          Statistical evaluation of Fixed-Time Controller vs AI Adaptive Signal Controller across all 7 demand scenarios.
        </p>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ background: 'rgba(255,255,255,0.03)', textAlign: 'left', borderBottom: '1px solid var(--border-color)' }}>
                <th style={{ padding: '12px 16px' }}>Scenario</th>
                <th style={{ padding: '12px 16px' }}>Fixed Wait (s)</th>
                <th style={{ padding: '12px 16px' }}>AI Adaptive Wait (s)</th>
                <th style={{ padding: '12px 16px' }}>Wait Reduction</th>
                <th style={{ padding: '12px 16px' }}>Fixed Queue</th>
                <th style={{ padding: '12px 16px' }}>AI Adaptive Queue</th>
                <th style={{ padding: '12px 16px' }}>Queue Reduction</th>
              </tr>
            </thead>
            <tbody>
              {benchmarkRows.map((row, idx) => (
                <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                  <td style={{ padding: '12px 16px', fontWeight: 600 }}>{row.scenario}</td>
                  <td style={{ padding: '12px 16px', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>{row.fixedWait}s</td>
                  <td style={{ padding: '12px 16px', color: 'var(--accent-green)', fontWeight: 600, fontFamily: 'var(--font-mono)' }}>{row.adaptWait}s</td>
                  <td style={{ padding: '12px 16px' }}>
                    <span className="badge badge-green">{row.impWait}</span>
                  </td>
                  <td style={{ padding: '12px 16px', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>{row.fixedQ} veh</td>
                  <td style={{ padding: '12px 16px', color: 'var(--accent-blue)', fontWeight: 600, fontFamily: 'var(--font-mono)' }}>{row.adaptQ} veh</td>
                  <td style={{ padding: '12px 16px' }}>
                    <span className="badge badge-blue">{row.impQ}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
