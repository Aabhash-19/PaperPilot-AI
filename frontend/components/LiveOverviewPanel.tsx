'use client';

import React, { useState } from 'react';
import { LiveDashboardState } from '../types';
import { ShieldAlert, ArrowRight, CheckCircle2, XCircle, Edit3, HelpCircle, Clock, Zap, AlertTriangle } from 'lucide-react';
import { sendOperatorFeedback } from '../services/api';

interface LiveOverviewPanelProps {
  data: LiveDashboardState;
  onRefresh: () => void;
}

export default function LiveOverviewPanel({ data, onRefresh }: LiveOverviewPanelProps) {
  const [selectedDecision, setSelectedDecision] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [rejectionReason, setRejectionReason] = useState('');
  const [showModifyModal, setShowModifyModal] = useState(false);
  const [modifiedStockFlow, setModifiedStockFlow] = useState<number>(62.5);

  const { live_telemetry, quality_state, risk_assessment, primary_recommendation, root_cause_explanation } = data;

  const handleFeedback = async (decision: string) => {
    if (!primary_recommendation) return;
    setIsSubmitting(true);
    try {
      await sendOperatorFeedback(
        primary_recommendation.recommendation_id,
        decision,
        decision === 'Modify' ? { variable: 'stock_flow', new_value: modifiedStockFlow } : undefined,
        rejectionReason || undefined
      );
      setSelectedDecision(decision);
      onRefresh();
    } catch (e) {
      console.error(e);
    } finally {
      setIsSubmitting(false);
    }
  };

  const progressPct = Math.min(100, Math.round((live_telemetry.elapsed_seconds / 300.0) * 100));

  return (
    <div className="space-y-6">
      {/* 1. Transition Progress & Quality Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Active Transition */}
        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800 backdrop-blur-sm">
          <div className="flex justify-between items-center mb-2">
            <span className="text-xs text-slate-400 uppercase font-semibold">Active Transition</span>
            <span className="text-xs font-mono text-blue-400 font-bold">{progressPct}% Complete</span>
          </div>
          <div className="text-lg font-bold text-slate-100 flex items-center gap-2">
            <span>{live_telemetry.current_grade}</span>
            <ArrowRight className="w-4 h-4 text-slate-500" />
            <span className="text-blue-400">{live_telemetry.target_grade}</span>
          </div>
          <div className="w-full bg-slate-800 h-2 rounded-full mt-3 overflow-hidden">
            <div className="bg-blue-500 h-full transition-all duration-500" style={{ width: `${progressPct}%` }} />
          </div>
        </div>

        {/* Current Basis Weight Quality State */}
        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800 backdrop-blur-sm">
          <div className="text-xs text-slate-400 uppercase font-semibold mb-1">Quality State (Basis Weight)</div>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-slate-100">{quality_state.current_basis_weight}</span>
            <span className="text-sm font-semibold text-slate-400">{quality_state.unit}</span>
          </div>
          <div className="text-xs text-slate-400 mt-2 flex justify-between">
            <span>Target: <b className="text-slate-200">{quality_state.target_basis_weight} GSM</b></span>
            <span className={quality_state.deviation_gsm < 0 ? 'text-amber-400' : 'text-emerald-400'}>
              Dev: {quality_state.deviation_gsm > 0 ? '+' : ''}{quality_state.deviation_gsm} GSM
            </span>
          </div>
        </div>

        {/* Off-Spec Risk Gauge */}
        <div className={`p-5 rounded-xl border backdrop-blur-sm ${
          risk_assessment.status === 'RED'
            ? 'bg-red-950/40 border-red-500/30'
            : risk_assessment.status === 'AMBER'
            ? 'bg-amber-950/40 border-amber-500/30'
            : 'bg-emerald-950/40 border-emerald-500/30'
        }`}>
          <div className="flex justify-between items-center mb-1">
            <span className="text-xs uppercase font-semibold text-slate-300">Off-Spec Risk (120s)</span>
            <AlertTriangle className={`w-4 h-4 ${
              risk_assessment.status === 'RED' ? 'text-red-400' : risk_assessment.status === 'AMBER' ? 'text-amber-400' : 'text-emerald-400'
            }`} />
          </div>
          <div className="text-3xl font-extrabold text-slate-100 mb-1">
            {risk_assessment.off_spec_probability_pct}%
          </div>
          <div className="text-xs text-slate-300">
            {risk_assessment.time_to_limit_crossing_sec
              ? `Est. spec limit crossing in ${risk_assessment.time_to_limit_crossing_sec}s`
              : 'Process currently inside specs'}
          </div>
        </div>

        {/* Remaining Stabilization Time */}
        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800 backdrop-blur-sm">
          <div className="text-xs text-slate-400 uppercase font-semibold mb-1">Est. Stabilization Time</div>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-extrabold text-blue-400">{risk_assessment.estimated_stab_time_min}</span>
            <span className="text-sm font-semibold text-slate-400">minutes</span>
          </div>
          <div className="text-xs text-slate-400 mt-2 flex items-center gap-1">
            <Clock className="w-3.5 h-3.5 text-blue-400" />
            <span>Target settling window: 60s continuous</span>
          </div>
        </div>
      </div>

      {/* 2. Primary Recommendation Banner */}
      <div className="bg-slate-900 border border-blue-500/30 rounded-2xl p-6 shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-96 h-96 bg-blue-500/5 rounded-full blur-3xl pointer-events-none" />

        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 border-b border-slate-800 pb-4 mb-6">
          <div>
            <div className="flex items-center space-x-2 text-blue-400 font-bold text-xs uppercase tracking-wider mb-1">
              <Zap className="w-4 h-4 fill-blue-400" />
              Primary Prescriptive Recommendation
            </div>
            <h2 className="text-xl font-extrabold text-slate-100">
              {primary_recommendation.status === 'RECOMMENDED'
                ? 'Adjust Stock Flow Setpoint to Prevent Off-Spec Overshoot'
                : 'Maintain Current Grade Recipe Setpoints'}
            </h2>
          </div>

          <div className="flex items-center space-x-4 bg-slate-950 px-4 py-2 rounded-xl border border-slate-800 text-xs">
            <div>
              <span className="text-slate-400 block">Risk Reduction</span>
              <span className="text-emerald-400 font-bold">{int_pct(primary_recommendation.risk_before)}% → {int_pct(primary_recommendation.risk_after)}%</span>
            </div>
            <div className="h-6 w-px bg-slate-800" />
            <div>
              <span className="text-slate-400 block">Confidence</span>
              <span className="text-blue-400 font-bold">{Math.round(primary_recommendation.confidence * 100)}%</span>
            </div>
          </div>
        </div>

        {/* Action List Table */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {primary_recommendation.actions.map((act, idx) => (
            <div key={idx} className="bg-slate-950/80 p-4 rounded-xl border border-slate-800">
              <div className="flex justify-between items-center mb-2">
                <span className="font-semibold text-slate-200 text-sm">{act.variable}</span>
                <span className={`text-xs px-2 py-0.5 rounded font-bold ${
                  act.action_type === 'ADJUST' ? 'bg-amber-500/20 text-amber-300' : 'bg-slate-800 text-slate-400'
                }`}>
                  {act.action_type}
                </span>
              </div>
              <div className="flex items-baseline space-x-3 mb-2">
                <div>
                  <span className="text-xs text-slate-500 block">Current</span>
                  <span className="text-lg font-bold text-slate-400">{act.current} {act.unit}</span>
                </div>
                <ArrowRight className="w-4 h-4 text-blue-400" />
                <div>
                  <span className="text-xs text-slate-500 block">Recommended</span>
                  <span className="text-lg font-extrabold text-blue-400">{act.recommended} {act.unit}</span>
                </div>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed border-t border-slate-800/80 pt-2">
                {act.reason}
              </p>
            </div>
          ))}
        </div>

        {/* Human-in-the-Loop Operator Feedback Controls */}
        <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="text-xs text-slate-300">
            <span className="font-bold text-slate-100 block mb-0.5">Operator Control Panel (Advisory Mode)</span>
            Record decision to confirm action or provide audit feedback.
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => handleFeedback('Accept')}
              disabled={isSubmitting || selectedDecision === 'Accept'}
              className="flex items-center space-x-1.5 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white text-xs font-bold rounded-lg transition-all shadow-lg shadow-emerald-600/20"
            >
              <CheckCircle2 className="w-4 h-4" />
              <span>{selectedDecision === 'Accept' ? 'ACCEPTED' : 'Accept Action'}</span>
            </button>

            <button
              onClick={() => handleFeedback('Reject')}
              disabled={isSubmitting || selectedDecision === 'Reject'}
              className="flex items-center space-x-1.5 px-3 py-2 bg-red-600/20 hover:bg-red-600/40 text-red-300 text-xs font-bold rounded-lg border border-red-500/30 transition-all"
            >
              <XCircle className="w-4 h-4" />
              <span>Reject</span>
            </button>

            <button
              onClick={() => setShowModifyModal(!showModifyModal)}
              className="flex items-center space-x-1.5 px-3 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-bold rounded-lg border border-slate-700 transition-all"
            >
              <Edit3 className="w-4 h-4" />
              <span>Modify</span>
            </button>

            <button
              onClick={() => handleFeedback('Already Performed')}
              className="px-3 py-2 bg-slate-800/60 hover:bg-slate-800 text-slate-400 text-xs font-medium rounded-lg"
            >
              Already Done
            </button>
          </div>
        </div>

        {/* Modify Modal Inline */}
        {showModifyModal && (
          <div className="mt-4 p-4 bg-slate-950 border border-blue-500/40 rounded-xl space-y-3">
            <h4 className="text-xs font-bold text-slate-200 uppercase">Modify Setpoint Value</h4>
            <div className="flex items-center space-x-3">
              <label className="text-xs text-slate-400">Stock Flow (L/min):</label>
              <input
                type="number"
                step="0.5"
                value={modifiedStockFlow}
                onChange={(e) => setModifiedStockFlow(parseFloat(e.target.value))}
                className="bg-slate-900 border border-slate-700 text-slate-100 text-xs px-3 py-1.5 rounded-lg w-32 focus:outline-none focus:border-blue-500"
              />
              <button
                onClick={() => {
                  handleFeedback('Modify');
                  setShowModifyModal(false);
                }}
                className="px-4 py-1.5 bg-blue-600 text-white text-xs font-bold rounded-lg hover:bg-blue-500"
              >
                Submit Modified Action
              </button>
            </div>
          </div>
        )}
      </div>

      {/* 3. Grounded Explanation 6-Question Panel */}
      {root_cause_explanation && root_cause_explanation.questions && (
        <div className="bg-slate-900 p-6 rounded-2xl border border-slate-800">
          <h3 className="text-sm font-bold text-slate-200 uppercase tracking-wider mb-4 flex items-center gap-2">
            <HelpCircle className="w-4 h-4 text-blue-400" />
            Explainable AI Rationale (6 Grounded Questions)
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">1. What May Happen?</span>
              <p className="text-xs text-slate-300">{root_cause_explanation.questions.what_may_happen}</p>
            </div>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">2. When?</span>
              <p className="text-xs text-slate-300">{root_cause_explanation.questions.when}</p>
            </div>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">3. Why? (Root Causes)</span>
              <p className="text-xs text-slate-300">{root_cause_explanation.questions.why}</p>
            </div>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">4. What Should Change?</span>
              <p className="text-xs text-slate-300">{root_cause_explanation.questions.what_should_change}</p>
            </div>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">5. What Evidence Supports It?</span>
              <p className="text-xs text-slate-300">{root_cause_explanation.questions.what_evidence_supports_it}</p>
            </div>

            <div className="bg-slate-950 p-4 rounded-xl border border-slate-800">
              <span className="text-xs font-bold text-blue-400 block mb-1">6. How Confident is the System?</span>
              <p className="text-xs text-slate-300">
                Prediction Confidence: <b>{root_cause_explanation.questions.prediction_confidence}</b> |
                Recommendation Confidence: <b>{root_cause_explanation.questions.recommendation_confidence}</b>
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function int_pct(val: number) {
  return Math.round((val || 0) * 100);
}
