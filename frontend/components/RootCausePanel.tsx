'use client';

import React from 'react';
import { LiveDashboardState } from '../types';
import ShapWaterfallChart from '../charts/ShapWaterfallChart';
import { ShieldAlert, TrendingUp, Cpu, Layers } from 'lucide-react';

interface RootCausePanelProps {
  data: LiveDashboardState;
}

export default function RootCausePanel({ data }: RootCausePanelProps) {
  const { root_cause_explanation } = data;
  const topCauses = root_cause_explanation?.top_root_causes || [];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* SHAP Waterfall Chart */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
          <div className="mb-4">
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <ShieldAlert className="w-5 h-5 text-red-400" />
              Tree SHAP Root-Cause Feature Attributions
            </h2>
            <p className="text-xs text-slate-400">
              Ranks the contribution of each process variable to the predicted off-spec probability.
            </p>
          </div>

          <ShapWaterfallChart rootCauses={topCauses} />
        </div>

        {/* Ranked Influential Variable Detail Table */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm flex flex-col justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2 mb-4">
              <TrendingUp className="w-5 h-5 text-blue-400" />
              Dominant Process Drivers & Lagged Relationships
            </h2>

            <div className="space-y-3">
              {topCauses.map((cause, idx) => (
                <div key={idx} className="bg-slate-950 p-3.5 rounded-xl border border-slate-800 flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <span className="w-6 h-6 rounded-full bg-slate-800 text-slate-300 font-bold text-xs flex items-center justify-center">
                      #{idx + 1}
                    </span>
                    <div>
                      <span className="text-xs font-bold text-slate-200 block">{cause.readable_name}</span>
                      <span className="text-xs text-slate-500 font-mono">Observed: {cause.value}</span>
                    </div>
                  </div>

                  <div className="text-right">
                    <span className={`text-xs font-bold px-2 py-0.5 rounded ${
                      cause.impact === 'INCREASES_RISK' ? 'bg-red-500/20 text-red-300' : 'bg-emerald-500/20 text-emerald-300'
                    }`}>
                      {cause.shap_contribution > 0 ? '+' : ''}{cause.shap_contribution} SHAP
                    </span>
                    <span className="text-xs text-slate-400 block mt-0.5">
                      {cause.impact === 'INCREASES_RISK' ? 'Elevates Risk' : 'Reduces Risk'}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 p-3 bg-slate-950/80 rounded-xl border border-slate-800 text-xs text-slate-400 flex items-center gap-2">
            <Cpu className="w-4 h-4 text-blue-400 flex-shrink-0" />
            <span>
              Tree SHAP calculated over 150 LightGBM gradient boosted decision trees without data leakage.
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
