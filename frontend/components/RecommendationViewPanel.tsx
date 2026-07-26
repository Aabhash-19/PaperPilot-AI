'use client';

import React from 'react';
import { LiveDashboardState } from '../types';
import { Cpu, ShieldCheck, ArrowRight, CheckCircle } from 'lucide-react';

interface RecommendationViewPanelProps {
  data: LiveDashboardState;
}

export default function RecommendationViewPanel({ data }: RecommendationViewPanelProps) {
  const { primary_recommendation } = data;
  const actions = primary_recommendation?.actions || [];

  return (
    <div className="space-y-6">
      <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
          <div>
            <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
              <Cpu className="w-5 h-5 text-blue-400" />
              Prescriptive Safe Setpoint Recommendation View
            </h2>
            <p className="text-xs text-slate-400">
              Evaluated using 3-layer counterfactual optimization subject to hard recipe limits and equipment ramp constraints.
            </p>
          </div>

          <div className="flex items-center space-x-3 bg-slate-950 px-4 py-2 rounded-xl border border-slate-800 text-xs">
            <ShieldCheck className="w-4 h-4 text-emerald-400" />
            <span className="text-slate-300">
              Layer 1 Recipe Constraints: <b className="text-emerald-400">ACTIVE & VERIFIED</b>
            </span>
          </div>
        </div>

        {/* Detailed Recommendation Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-slate-950 text-slate-400 uppercase font-semibold border-b border-slate-800">
                <th className="py-3 px-4">Process Variable</th>
                <th className="py-3 px-4">Current Value</th>
                <th className="py-3 px-4">Recommended Setpoint</th>
                <th className="py-3 px-4">Safe Recipe Range</th>
                <th className="py-3 px-4">Action Type</th>
                <th className="py-3 px-4">Engineering Rationale</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800 text-slate-200">
              {actions.map((act, idx) => (
                <tr key={idx} className="hover:bg-slate-800/40 transition-all">
                  <td className="py-4 px-4 font-bold text-slate-100 flex items-center gap-2">
                    <CheckCircle className="w-4 h-4 text-blue-400" />
                    {act.variable}
                  </td>
                  <td className="py-4 px-4 font-mono text-slate-400">
                    {act.current} {act.unit}
                  </td>
                  <td className="py-4 px-4 font-mono font-extrabold text-blue-400">
                    {act.recommended} {act.unit}
                  </td>
                  <td className="py-4 px-4 font-mono text-slate-400">
                    {act.safe_range}
                  </td>
                  <td className="py-4 px-4">
                    <span className={`px-2.5 py-1 rounded text-xs font-bold ${
                      act.action_type === 'ADJUST'
                        ? 'bg-amber-500/20 text-amber-300 border border-amber-500/30'
                        : 'bg-slate-800 text-slate-400 border border-slate-700'
                    }`}>
                      {act.action_type}
                    </span>
                  </td>
                  <td className="py-4 px-4 text-slate-300 max-w-xs leading-relaxed">
                    {act.reason}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Expected Impact & Counterfactual Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800">
          <h3 className="text-xs uppercase font-bold text-slate-400 mb-3">Predicted Off-Spec Risk Reduction</h3>
          <div className="flex items-center space-x-4">
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-center flex-1">
              <span className="text-xs text-slate-500 block">Before Action</span>
              <span className="text-2xl font-extrabold text-red-400">{Math.round(primary_recommendation.risk_before * 100)}%</span>
            </div>
            <ArrowRight className="w-5 h-5 text-slate-500" />
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-center flex-1">
              <span className="text-xs text-slate-500 block">After Action</span>
              <span className="text-2xl font-extrabold text-emerald-400">{Math.round(primary_recommendation.risk_after * 100)}%</span>
            </div>
          </div>
        </div>

        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800">
          <h3 className="text-xs uppercase font-bold text-slate-400 mb-3">Predicted Stabilization Time Reduction</h3>
          <div className="flex items-center space-x-4">
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-center flex-1">
              <span className="text-xs text-slate-500 block">Before Action</span>
              <span className="text-2xl font-extrabold text-amber-400">{primary_recommendation.stab_time_before_min} min</span>
            </div>
            <ArrowRight className="w-5 h-5 text-slate-500" />
            <div className="bg-slate-950 p-3 rounded-lg border border-slate-800 text-center flex-1">
              <span className="text-xs text-slate-500 block">After Action</span>
              <span className="text-2xl font-extrabold text-blue-400">{primary_recommendation.stab_time_after_min} min</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
