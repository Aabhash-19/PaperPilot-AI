'use client';

import React from 'react';
import { LiveDashboardState } from '../types';
import TrajectoryChart from '../charts/TrajectoryChart';
import { Activity, Clock, ShieldAlert, BarChart2 } from 'lucide-react';

interface ForecastViewPanelProps {
  data: LiveDashboardState;
}

export default function ForecastViewPanel({ data }: ForecastViewPanelProps) {
  const { forecast_trajectory, quality_state, live_telemetry } = data;

  return (
    <div className="space-y-6">
      <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
          <div>
            <h2 className="text-lg font-bold text-slate-100 flex items-center gap-2">
              <BarChart2 className="w-5 h-5 text-blue-400" />
              Multi-Horizon Basis Weight Trajectory Forecast
            </h2>
            <p className="text-xs text-slate-400">
              Direct LightGBM multi-step forecast over the next 180 seconds with ±2.5% quality specification limits.
            </p>
          </div>

          <div className="flex space-x-3 text-xs">
            <div className="bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800">
              <span className="text-slate-500 block">Target Setpoint</span>
              <span className="font-bold text-sky-400">{quality_state.target_basis_weight} GSM</span>
            </div>

            <div className="bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800">
              <span className="text-slate-500 block">Upper Spec (+2.5%)</span>
              <span className="font-bold text-red-400">{quality_state.upper_limit_gsm} GSM</span>
            </div>

            <div className="bg-slate-950 px-3 py-1.5 rounded-lg border border-slate-800">
              <span className="text-slate-500 block">Lower Spec (-2.5%)</span>
              <span className="font-bold text-red-400">{quality_state.lower_limit_gsm} GSM</span>
            </div>
          </div>
        </div>

        {/* ECharts Interactive Chart */}
        <TrajectoryChart
          trajectory={forecast_trajectory}
          currentBasisWeight={quality_state.current_basis_weight}
          elapsedSeconds={live_telemetry.elapsed_seconds}
        />
      </div>

      {/* Sensor Trajectory Context & Key Markers */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 mb-2">
            <Clock className="w-4 h-4 text-blue-400" />
            <span>Forecast Horizon</span>
          </div>
          <div className="text-xl font-bold text-slate-200">180 Seconds (3 Min)</div>
          <p className="text-xs text-slate-500 mt-1">
            Calculated direct step predictions updated every 5 seconds.
          </p>
        </div>

        <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 mb-2">
            <Activity className="w-4 h-4 text-emerald-400" />
            <span>Model Uncertainty</span>
          </div>
          <div className="text-xl font-bold text-slate-200">±0.35 to ±1.40 GSM</div>
          <p className="text-xs text-slate-500 mt-1">
            Expanding 95% confidence interval over the 180s horizon.
          </p>
        </div>

        <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 mb-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            <span>Predicted Spec Violation</span>
          </div>
          <div className="text-xl font-bold text-amber-400">
            {quality_state.deviation_gsm < -1.5 ? 'Lower Limit at +90s' : 'No Violation Expected'}
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Automatic warning lead time of 120s provided to the operator.
          </p>
        </div>
      </div>
    </div>
  );
}
