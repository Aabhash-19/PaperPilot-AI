'use client';

import React from 'react';
import CorrelationHeatmapChart from '../charts/CorrelationHeatmapChart';
import { Compass, AlertCircle, Layers, GitCompare } from 'lucide-react';

export default function CorrelationExplorerPanel() {
  const mutualInfoRankings = [
    { feature: 'Stock Flow to Speed Ratio', score: 0.48, description: 'Highest non-linear mutual dependence with Basis Weight transient' },
    { feature: 'Stock Flow Rate of Change (Ramp)', score: 0.42, description: 'Key driver of headbox mass delivery rate' },
    { feature: 'Steam Pressure (Lagged 30s)', score: 0.35, description: 'Controls thermal sheet drying and moisture coupling' },
    { feature: 'Filler Flow / Stock Flow Ratio', score: 0.29, description: 'Influences paper ash content and web density' },
    { feature: 'Machine Speed Acceleration', score: 0.24, description: 'Alters web tension and paper sheet thickness' }
  ];

  return (
    <div className="space-y-6">
      {/* Causation Warning Banner */}
      <div className="bg-amber-500/10 border border-amber-500/30 p-4 rounded-xl flex items-start space-x-3 text-amber-200 text-xs">
        <AlertCircle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
        <div>
          <span className="font-bold block text-amber-300">CAUTION: CORRELATION DOES NOT IMPLY CAUSATION</span>
          Statistical correlations and mutual information indicate patterns across historical transitions, but process setpoint changes must always adhere to physical paper-machine transport dynamics and safety constraints.
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Heatmap */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
          <div className="mb-4">
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Compass className="w-5 h-5 text-blue-400" />
              Multivariable Correlation Heatmap
            </h2>
            <p className="text-xs text-slate-400">
              Pairwise Pearson correlation coefficients across key telemetry signals.
            </p>
          </div>

          <CorrelationHeatmapChart />
        </div>

        {/* Mutual Information Rankings */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
          <div className="mb-4">
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Layers className="w-5 h-5 text-emerald-400" />
              Mutual-Information Feature Rankings
            </h2>
            <p className="text-xs text-slate-400">
              Measures non-linear dependency strength between process variables and quality specification limits.
            </p>
          </div>

          <div className="space-y-3">
            {mutualInfoRankings.map((item, idx) => (
              <div key={idx} className="bg-slate-950 p-4 rounded-xl border border-slate-800">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-xs font-bold text-slate-200">{item.feature}</span>
                  <span className="text-xs font-mono font-bold text-emerald-400">MI Score: {item.score}</span>
                </div>
                <div className="w-full bg-slate-900 h-1.5 rounded-full overflow-hidden mb-2">
                  <div className="bg-emerald-500 h-full rounded-full" style={{ width: `${item.score * 100}%` }} />
                </div>
                <p className="text-xs text-slate-400">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
