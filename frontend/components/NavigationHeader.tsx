'use client';

import React from 'react';
import { Activity, ShieldAlert, Cpu, Database, BarChart2, Layers, Compass, CheckCircle2 } from 'lucide-react';

interface NavigationHeaderProps {
  activeTab: string;
  setActiveTab: (tab: string) => void;
  machineStatus: 'GREEN' | 'AMBER' | 'RED';
  isLive: boolean;
}

export default function NavigationHeader({ activeTab, setActiveTab, machineStatus, isLive }: NavigationHeaderProps) {
  const tabs = [
    { id: 'overview', label: 'Live Overview', icon: Activity },
    { id: 'forecast', label: 'Forecast View', icon: BarChart2 },
    { id: 'rootcause', label: 'Root-Cause & SHAP', icon: ShieldAlert },
    { id: 'recommendation', label: 'Safe Recommendations', icon: Cpu },
    { id: 'correlation', label: 'Correlation Explorer', icon: Compass },
    { id: 'historical', label: 'Historical Memory', icon: Database },
    { id: 'metrics', label: 'Model Performance', icon: CheckCircle2 }
  ];

  return (
    <header className="bg-slate-950 border-b border-slate-800 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 py-3 flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Brand Logo & System Status */}
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-blue-600 rounded-lg shadow-lg shadow-blue-500/20 text-white font-bold text-xl tracking-wider flex items-center gap-2">
            <Layers className="w-6 h-6" />
            PAPERPILOT AI
          </div>
          <div>
            <h1 className="text-sm font-semibold text-slate-200">Explainable Grade-Change Intelligence</h1>
            <p className="text-xs text-slate-400">Paper Manufacturing Advisory Copilot</p>
          </div>
        </div>

        {/* Live Status Indicators */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2 bg-slate-900 px-3 py-1.5 rounded-full border border-slate-800">
            <span className={`w-2.5 h-2.5 rounded-full ${isLive ? 'bg-emerald-500 animate-ping' : 'bg-slate-500'}`} />
            <span className="text-xs font-mono text-slate-300">{isLive ? 'SIMULATOR LIVE' : 'PAUSED'}</span>
          </div>

          <div className={`flex items-center space-x-2 px-3 py-1.5 rounded-full text-xs font-bold border ${
            machineStatus === 'RED'
              ? 'bg-red-500/10 text-red-400 border-red-500/30'
              : machineStatus === 'AMBER'
              ? 'bg-amber-500/10 text-amber-400 border-amber-500/30'
              : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
          }`}>
            <span>OFF-SPEC RISK: {machineStatus}</span>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 flex space-x-1 overflow-x-auto border-t border-slate-800/60 scrollbar-none">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 px-4 py-2.5 text-xs font-medium border-b-2 transition-all whitespace-nowrap ${
                isActive
                  ? 'border-blue-500 text-blue-400 bg-blue-500/10'
                  : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-900/50'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>
    </header>
  );
}
