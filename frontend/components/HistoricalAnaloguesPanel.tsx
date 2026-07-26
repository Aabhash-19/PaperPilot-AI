'use client';

import React, { useEffect, useState } from 'react';
import { fetchSimilarTransitions } from '../services/api';
import { Database, CheckCircle2, XCircle, ArrowRight, Layers } from 'lucide-react';
import { TransitionMeta } from '../types';

export default function HistoricalAnaloguesPanel() {
  const [analogues, setAnalogues] = useState<TransitionMeta[]>([]);
  const [summaryEvidence, setSummaryEvidence] = useState<string>('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const res = await fetchSimilarTransitions('TR_0001');
        setAnalogues(res.top_analogues || []);
        setSummaryEvidence(res.summary_evidence || '');
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="space-y-6">
      {/* Evidence Summary Banner */}
      <div className="bg-blue-600/10 border border-blue-500/30 p-5 rounded-2xl">
        <div className="flex items-center space-x-2 text-blue-400 font-bold text-xs uppercase mb-1">
          <Database className="w-4 h-4" />
          Historical Process Memory Evidence
        </div>
        <p className="text-sm font-semibold text-slate-200 leading-relaxed">
          {summaryEvidence || 'Retrieving similar historical transition patterns...'}
        </p>
      </div>

      <div className="bg-slate-900/80 p-6 rounded-2xl border border-slate-800 backdrop-blur-sm">
        <h2 className="text-base font-bold text-slate-100 flex items-center gap-2 mb-4">
          <Layers className="w-5 h-5 text-blue-400" />
          Top K-Nearest Historical Transition Analogues
        </h2>

        {loading ? (
          <div className="p-8 text-center text-slate-400">Loading historical transition analogues...</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-950 text-slate-400 uppercase font-semibold border-b border-slate-800">
                  <th className="py-3 px-4">Transition ID</th>
                  <th className="py-3 px-4">Grade Pair</th>
                  <th className="py-3 px-4">Similarity Match</th>
                  <th className="py-3 px-4">Outcome</th>
                  <th className="py-3 px-4">Stabilization Time</th>
                  <th className="py-3 px-4">Max Dev</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800 text-slate-200">
                {analogues.map((trans, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition-all">
                    <td className="py-3.5 px-4 font-mono font-bold text-blue-400">
                      {trans.transition_id}
                    </td>
                    <td className="py-3.5 px-4 font-medium flex items-center gap-1.5">
                      <span>{trans.source_grade}</span>
                      <ArrowRight className="w-3 h-3 text-slate-500" />
                      <span className="text-slate-100">{trans.target_grade}</span>
                    </td>
                    <td className="py-3.5 px-4 font-mono">
                      <span className="bg-blue-500/20 text-blue-300 px-2 py-0.5 rounded font-bold">
                        {Math.round((trans.similarity_score || 0.85) * 100)}% Match
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      {trans.is_successful ? (
                        <span className="flex items-center gap-1 text-emerald-400 font-bold">
                          <CheckCircle2 className="w-3.5 h-3.5" /> Successful
                        </span>
                      ) : (
                        <span className="flex items-center gap-1 text-red-400 font-bold">
                          <XCircle className="w-3.5 h-3.5" /> Off-Spec Lag
                        </span>
                      )}
                    </td>
                    <td className="py-3.5 px-4 font-mono text-slate-300">
                      {Math.round(trans.stabilization_duration / 60.0 * 10) / 10} minutes
                    </td>
                    <td className="py-3.5 px-4 font-mono text-slate-400">
                      {(trans.maximum_deviation * 100).toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
