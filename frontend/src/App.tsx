import React, { useState, useEffect } from 'react';
import { Navbar } from './components/Navbar';
import { OverviewPage } from './pages/OverviewPage';
import { PredictionPage } from './pages/PredictionPage';
import { OptimizationPage } from './pages/OptimizationPage';
import { SimulationPage } from './pages/SimulationPage';
import { VideoAnalyticsPage } from './pages/VideoAnalyticsPage';
import { ExperimentsPage } from './pages/ExperimentsPage';
import { fetchIntersectionState, fetchPredictions } from './services/api';
import { IntersectionState, CongestionPrediction } from './types';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [intersectionState, setIntersectionState] = useState<IntersectionState | null>(null);
  const [predictions, setPredictions] = useState<CongestionPrediction[]>([]);

  useEffect(() => {
    const loadData = async () => {
      const state = await fetchIntersectionState();
      const preds = await fetchPredictions();
      setIntersectionState(state);
      setPredictions(preds);
    };

    loadData();
    const interval = setInterval(loadData, 2000);
    return () => clearInterval(interval);
  }, []);

  if (!intersectionState) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', color: '#9ca3af' }}>
        Loading AI Traffic Optimizer Platform...
      </div>
    );
  }

  return (
    <div style={{ minHeight: '100vh', paddingBottom: '40px' }}>
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} systemStatus="SYSTEM ONLINE" />
      
      <main style={{ maxWidth: '1400px', margin: '0 auto', padding: '0 24px' }}>
        {activeTab === 'overview' && <OverviewPage state={intersectionState} />}
        {activeTab === 'prediction' && <PredictionPage predictions={predictions} />}
        {activeTab === 'optimization' && <OptimizationPage state={intersectionState} />}
        {activeTab === 'simulation' && <SimulationPage />}
        {activeTab === 'video' && <VideoAnalyticsPage />}
        {activeTab === 'experiments' && <ExperimentsPage />}
      </main>
    </div>
  );
};

export default App;
