'use client';

import React, { useEffect, useState } from 'react';
import dynamic from 'next/dynamic';
import { RootCauseItem } from '../types';

const ReactECharts = dynamic(() => import('echarts-for-react'), { ssr: false });

interface ShapWaterfallChartProps {
  rootCauses: RootCauseItem[];
}

export default function ShapWaterfallChart({ rootCauses }: ShapWaterfallChartProps) {
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted || !rootCauses || rootCauses.length === 0) {
    return <div className="p-8 text-center text-slate-400">Loading SHAP attributions...</div>;
  }

  const sortedCauses = [...rootCauses].sort((a, b) => Math.abs(a.shap_contribution) - Math.abs(b.shap_contribution));
  const categories = sortedCauses.map((c) => c.readable_name);
  const values = sortedCauses.map((c) => c.shap_contribution);

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#0f172a',
      borderColor: '#334155',
      textStyle: { color: '#f8fafc' },
      axisPointer: { type: 'shadow' },
      formatter: (params: any) => {
        const item = params[0];
        const cause = sortedCauses[item.dataIndex];
        return `
          <div className="font-bold border-b border-slate-700 pb-1 mb-1">${cause.readable_name}</div>
          <div>Observed Value: <b>${cause.value}</b></div>
          <div>SHAP Contribution: <b style="color:${cause.impact === 'INCREASES_RISK' ? '#ef4444' : '#10b981'}">${cause.shap_contribution > 0 ? '+' : ''}${cause.shap_contribution}</b></div>
          <div className="text-xs text-slate-400 mt-1">${cause.impact === 'INCREASES_RISK' ? 'Increases off-spec risk' : 'Reduces off-spec risk'}</div>
        `;
      }
    },
    grid: {
      left: '3%',
      right: '8%',
      bottom: '3%',
      top: '5%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#94a3b8' },
      splitLine: { lineStyle: { color: '#1e293b' } }
    },
    yAxis: {
      type: 'category',
      data: categories,
      axisLine: { lineStyle: { color: '#475569' } },
      axisLabel: { color: '#e2e8f0', fontSize: 11 }
    },
    series: [
      {
        name: 'SHAP Contribution',
        type: 'bar',
        data: values.map((val) => ({
          value: val,
          itemStyle: {
            color: val > 0 ? '#ef4444' : '#10b981',
            borderRadius: val > 0 ? [0, 4, 4, 0] : [4, 0, 0, 4]
          }
        })),
        label: {
          show: true,
          position: 'right',
          color: '#94a3b8',
          formatter: (p: any) => `${p.value > 0 ? '+' : ''}${p.value}`
        }
      }
    ]
  };

  return (
    <div className="w-full h-72 bg-slate-900/60 p-4 rounded-xl border border-slate-800 backdrop-blur-sm">
      <ReactECharts option={option} style={{ height: '100%', width: '100%' }} />
    </div>
  );
}
