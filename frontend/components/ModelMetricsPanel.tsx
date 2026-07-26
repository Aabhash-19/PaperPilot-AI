'use client';

import React, { useEffect, useState } from 'react';
import { fetchModelMetrics } from '../services/api';
import { CheckCircle2, ShieldCheck, Activity, Award } from 'lucide-react';

export default function ModelMetricsPanel() {
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => {
    async function load() {
      const data = await fetchModelMetrics();
      setMetrics(data);
    }
    load();
  }, []);

  if (!metrics) {
    return <div className="p-8 text-center text-slate-400">Loading model performance metrics...</div>;
  }

  const { risk_classifier, trajectory_forecaster, operational_impact } = metrics;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Risk Classifier Card */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-bold text-blue-400 uppercase mb-2">
            <ShieldCheck className="w-4 h-4" />
            Off-Spec Risk Classifier
          </div>
          <div className="text-xl font-bold text-slate-100 mb-4">{risk_classifier.model_type}</div>

          <div className="space-y-2.5 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Recall Score</span>
              <span className="font-bold text-emerald-400">{(risk_classifier.recall * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Precision Score</span>
              <span className="font-bold text-blue-400">{(risk_classifier.precision * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">F1 Score</span>
              <span className="font-bold text-slate-200">{(risk_classifier.f1_score * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">False Alarm Rate</span>
              <span className="font-bold text-amber-400">{risk_classifier.false_alarm_rate}</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-slate-400">Warning Lead Time</span>
              <span className="font-bold text-slate-200">{risk_classifier.warning_lead_time_sec} sec</span>
            </div>
          </div>
        </div>

        {/* Forecaster Card */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-bold text-emerald-400 uppercase mb-2">
            <Activity className="w-4 h-4" />
            Basis Weight Forecaster
          </div>
          <div className="text-xl font-bold text-slate-100 mb-4">{trajectory_forecaster.model_type}</div>

          <div className="space-y-2.5 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Mean Absolute Error (MAE)</span>
              <span className="font-bold text-emerald-400">{trajectory_forecaster.mae_gsm} GSM</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Root Mean Squared Error (RMSE)</span>
              <span className="font-bold text-blue-400">{trajectory_forecaster.rmse_gsm} GSM</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-slate-400">Max Trajectory Error</span>
              <span className="font-bold text-slate-200">{trajectory_forecaster.max_trajectory_error_gsm} GSM</span>
            </div>
          </div>
        </div>

        {/* Operational Impact Card */}
        <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800">
          <div className="flex items-center space-x-2 text-xs font-bold text-amber-400 uppercase mb-2">
            <Award className="w-4 h-4" />
            Operational & Business Impact
          </div>
          <div className="text-xl font-bold text-slate-100 mb-4">Measured Outcomes</div>

          <div className="space-y-2.5 text-xs">
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Estimated Waste Reduction</span>
              <span className="font-bold text-emerald-400">{operational_impact.waste_reduction_est_pct}</span>
            </div>
            <div className="flex justify-between py-1 border-b border-slate-800">
              <span className="text-slate-400">Stabilization Time Improvement</span>
              <span className="font-bold text-blue-400">{operational_impact.stabilization_time_reduction_min}</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-slate-400">Operator Acceptance Rate</span>
              <span className="font-bold text-slate-200">{operational_impact.operator_recommendation_acceptance_rate}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
