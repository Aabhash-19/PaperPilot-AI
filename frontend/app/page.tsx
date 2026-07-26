'use client';

import React, { useEffect, useState } from 'react';
import NavigationHeader from '../components/NavigationHeader';
import LiveOverviewPanel from '../components/LiveOverviewPanel';
import ForecastViewPanel from '../components/ForecastViewPanel';
import RootCausePanel from '../components/RootCausePanel';
import RecommendationViewPanel from '../components/RecommendationViewPanel';
import CorrelationExplorerPanel from '../components/CorrelationExplorerPanel';
import HistoricalAnaloguesPanel from '../components/HistoricalAnaloguesPanel';
import ModelMetricsPanel from '../components/ModelMetricsPanel';
import SimulatorControlBar from '../components/SimulatorControlBar';

import { LiveDashboardState } from '../types';
import { fetchLiveDashboardState, createLiveWebSocket } from '../services/api';

export default function PaperPilotDashboardPage() {
  const [activeTab, setActiveTab] = useState('overview');
  const [dashboardData, setDashboardData] = useState<LiveDashboardState | null>(null);
  const [isLive, setIsLive] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    try {
      const data = await fetchLiveDashboardState();
      setDashboardData(data);
      setError(null);
    } catch (err: any) {
      console.error('Failed to load dashboard data', err);
      setError('Connecting to PaperPilot AI backend engine...');
    }
  };

  useEffect(() => {
    // Initial fetch
    loadData();

    // Setup WebSockets with polling fallback
    const ws = createLiveWebSocket((newData) => {
      setDashboardData(newData);
      setIsLive(true);
      setError(null);
    });

    const interval = setInterval(() => {
      if (!ws || ws.readyState !== WebSocket.OPEN) {
        loadData();
      }
    }, 2000);

    return () => {
      clearInterval(interval);
      if (ws) ws.close();
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans selection:bg-blue-500 selection:text-white">
      {/* Navigation & Header */}
      <NavigationHeader
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        machineStatus={dashboardData?.risk_assessment?.status || 'GREEN'}
        isLive={isLive}
      />

      {/* Main Content Viewport */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-6 space-y-6">
        {error && !dashboardData && (
          <div className="bg-blue-500/10 border border-blue-500/30 p-6 rounded-2xl text-center text-blue-300 text-sm animate-pulse">
            {error}
          </div>
        )}

        {dashboardData && (
          <>
            {activeTab === 'overview' && (
              <LiveOverviewPanel data={dashboardData} onRefresh={loadData} />
            )}

            {activeTab === 'forecast' && (
              <ForecastViewPanel data={dashboardData} />
            )}

            {activeTab === 'rootcause' && (
              <RootCausePanel data={dashboardData} />
            )}

            {activeTab === 'recommendation' && (
              <RecommendationViewPanel data={dashboardData} />
            )}

            {activeTab === 'correlation' && (
              <CorrelationExplorerPanel />
            )}

            {activeTab === 'historical' && (
              <HistoricalAnaloguesPanel />
            )}

            {activeTab === 'metrics' && (
              <ModelMetricsPanel />
            )}
          </>
        )}
      </main>

      {/* Interactive Simulator Control Footer Bar */}
      <SimulatorControlBar onRefresh={loadData} />
    </div>
  );
}
