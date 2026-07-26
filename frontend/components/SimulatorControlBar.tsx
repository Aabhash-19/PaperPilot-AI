'use client';

import React, { useState } from 'react';
import { controlSimulator } from '../services/api';
import { Play, Pause, AlertTriangle, RefreshCw } from 'lucide-react';

interface SimulatorControlBarProps {
  onRefresh: () => void;
}

export default function SimulatorControlBar({ onRefresh }: SimulatorControlBarProps) {
  const [isBusy, setIsBusy] = useState(false);

  const handleStartGradeChange = async (targetGrade: string) => {
    setIsBusy(true);
    try {
      await controlSimulator('CHANGE_GRADE', targetGrade);
      onRefresh();
    } catch (e) {
      console.error(e);
    } finally {
      setIsBusy(false);
    }
  };

  const handlePerturb = async (variable: string, val: number) => {
    setIsBusy(true);
    try {
      await controlSimulator('OVERRIDE_SETPOINT', undefined, variable, val);
      onRefresh();
    } catch (e) {
      console.error(e);
    } finally {
      setIsBusy(false);
    }
  };

  return (
    <div className="bg-slate-950 border-t border-slate-800 p-4 sticky bottom-0 z-40">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-2 text-xs text-slate-300 font-semibold">
          <RefreshCw className={`w-4 h-4 text-blue-400 ${isBusy ? 'animate-spin' : ''}`} />
          <span>Interactive Simulator Control Bar</span>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <span className="text-xs text-slate-400">Trigger Grade Change:</span>
          <button
            onClick={() => handleStartGradeChange('Grade_80GSM')}
            disabled={isBusy}
            className="px-3 py-1.5 bg-blue-600/20 hover:bg-blue-600/40 border border-blue-500/40 text-blue-300 text-xs font-bold rounded-lg transition-all"
          >
            60 → 80 GSM
          </button>
          <button
            onClick={() => handleStartGradeChange('Grade_100GSM')}
            disabled={isBusy}
            className="px-3 py-1.5 bg-purple-600/20 hover:bg-purple-600/40 border border-purple-500/40 text-purple-300 text-xs font-bold rounded-lg transition-all"
          >
            80 → 100 GSM
          </button>
          <button
            onClick={() => handleStartGradeChange('Grade_60GSM')}
            disabled={isBusy}
            className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-bold rounded-lg transition-all"
          >
            100 → 60 GSM
          </button>

          <div className="h-4 w-px bg-slate-800 mx-1" />

          <span className="text-xs text-slate-400">Inject Process Perturbation:</span>
          <button
            onClick={() => handlePerturb('stock_flow', 45.0)}
            disabled={isBusy}
            className="px-3 py-1.5 bg-red-600/20 hover:bg-red-600/40 border border-red-500/40 text-red-300 text-xs font-bold rounded-lg transition-all flex items-center gap-1"
          >
            <AlertTriangle className="w-3.5 h-3.5" />
            Stock Flow Lag (-15%)
          </button>
          <button
            onClick={() => handlePerturb('speed', 860.0)}
            disabled={isBusy}
            className="px-3 py-1.5 bg-amber-600/20 hover:bg-amber-600/40 border border-amber-500/40 text-amber-300 text-xs font-bold rounded-lg transition-all"
          >
            Speed Acceleration (+10%)
          </button>
        </div>
      </div>
    </div>
  );
}
