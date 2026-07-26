'use client';

import React, { useEffect, useState } from 'react';
import dynamic from 'next/dynamic';
import { ForecastTrajectory } from '../types';

const ReactECharts = dynamic(() => import('echarts-for-react'), { ssr: false });

interface TrajectoryChartProps {
  trajectory: ForecastTrajectory;
  currentBasisWeight: number;
  elapsedSeconds: number;
}

export default function TrajectoryChart({ trajectory, currentBasisWeight, elapsedSeconds }: TrajectoryChartProps) {
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted || !trajectory || !trajectory.timestamps_sec) {
    return <div className="p-8 text-center text-slate-400">Loading forecast trajectory chart...</div>;
  }

  const {
    timestamps_sec,
    predicted_basis_weight,
    confidence_upper,
    confidence_lower,
    target_setpoint,
    upper_spec_limit,
    lower_spec_limit
  } = trajectory;

  const xAxisData = timestamps_sec.map((s) => `+${s}s`);

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#0f172a',
      borderColor: '#334155',
      textStyle: { color: '#f8fafc' },
      formatter: (params: any) => {
        let res = `<div className="font-bold border-b border-slate-700 pb-1 mb-1">${params[0].name}</div>`;
        params.forEach((item: any) => {
          if (item.value !== undefined && item.seriesName) {
            res += `<div style="color:${item.color}">${item.seriesName}: <b>${item.value} GSM</b></div>`;
          }
        });
        return res;
      }
    },
    legend: {
      data: ['Target Setpoint', 'Upper Spec Limit (+2.5%)', 'Lower Spec Limit (-2.5%)', 'Forecast Trajectory', '95% Confidence Band'],
      textStyle: { color: '#94a3b8' },
      top: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xAxisData,
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8' }
    },
    yAxis: {
      type: 'value',
      min: Math.floor(lower_spec_limit - 2.0),
      max: Math.ceil(upper_spec_limit + 2.0),
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8', formatter: '{value} GSM' },
      splitLine: { lineStyle: { color: '#1e293b' } }
    },
    series: [
      {
        name: 'Target Setpoint',
        type: 'line',
        data: new Array(timestamps_sec.length).fill(target_setpoint),
        symbol: 'none',
        lineStyle: { color: '#38bdf8', type: 'dashed', width: 2 }
      },
      {
        name: 'Upper Spec Limit (+2.5%)',
        type: 'line',
        data: new Array(timestamps_sec.length).fill(upper_spec_limit),
        symbol: 'none',
        lineStyle: { color: '#ef4444', type: 'dotted', width: 1.5 }
      },
      {
        name: 'Lower Spec Limit (-2.5%)',
        type: 'line',
        data: new Array(timestamps_sec.length).fill(lower_spec_limit),
        symbol: 'none',
        lineStyle: { color: '#ef4444', type: 'dotted', width: 1.5 }
      },
      {
        name: '95% Confidence Band',
        type: 'line',
        data: confidence_upper,
        lineStyle: { opacity: 0 },
        stack: 'confidence-band',
        symbol: 'none'
      },
      {
        name: 'Confidence Band Area',
        type: 'line',
        data: confidence_upper.map((u, idx) => u - confidence_lower[idx]),
        lineStyle: { opacity: 0 },
        areaStyle: { color: 'rgba(56, 189, 248, 0.15)' },
        stack: 'confidence-band',
        symbol: 'none'
      },
      {
        name: 'Forecast Trajectory',
        type: 'line',
        smooth: true,
        data: predicted_basis_weight,
        symbol: 'circle',
        symbolSize: 6,
        itemStyle: { color: '#f59e0b' },
        lineStyle: { color: '#f59e0b', width: 3 },
        markPoint: {
          data: [
            {
              type: 'min',
              name: 'Lowest Predicted GSM',
              itemStyle: { color: '#ef4444' }
            }
          ]
        }
      }
    ]
  };

  return (
    <div className="w-full h-80 bg-slate-900/60 p-4 rounded-xl border border-slate-800 backdrop-blur-sm">
      <ReactECharts option={option} style={{ height: '100%', width: '100%' }} />
    </div>
  );
}
