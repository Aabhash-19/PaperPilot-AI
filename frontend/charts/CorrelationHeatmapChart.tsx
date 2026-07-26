'use client';

import React, { useEffect, useState } from 'react';
import dynamic from 'next/dynamic';

const ReactECharts = dynamic(() => import('echarts-for-react'), { ssr: false });

export default function CorrelationHeatmapChart() {
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  if (!isMounted) {
    return <div className="p-8 text-center text-slate-400">Loading correlation matrix...</div>;
  }

  const variables = ['Basis Weight', 'Stock Flow', 'Speed', 'Steam Pressure', 'Filler Flow', 'Moisture'];
  
  const data = [
    [0, 0, 1.0],  [0, 1, 0.88], [0, 2, -0.72], [0, 3, 0.35], [0, 4, 0.42], [0, 5, 0.65],
    [1, 0, 0.88], [1, 1, 1.0],  [1, 2, -0.65], [1, 3, 0.28], [1, 4, 0.38], [1, 5, 0.58],
    [2, 0, -0.72],[2, 1, -0.65],[2, 2, 1.0],   [2, 3, -0.45],[2, 4, -0.30],[2, 5, -0.52],
    [3, 0, 0.35], [3, 1, 0.28], [3, 2, -0.45], [3, 3, 1.0],  [3, 4, 0.15], [3, 5, -0.78],
    [4, 0, 0.42], [4, 1, 0.38], [4, 2, -0.30], [4, 3, 0.15], [4, 4, 1.0],  [4, 5, 0.20],
    [5, 0, 0.65], [5, 1, 0.58], [5, 2, -0.52], [5, 3, -0.78],[5, 4, 0.20], [5, 5, 1.0]
  ];

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      position: 'top',
      backgroundColor: '#0f172a',
      borderColor: '#334155',
      textStyle: { color: '#f8fafc' },
      formatter: (params: any) => {
        const var1 = variables[params.value[0]];
        const var2 = variables[params.value[1]];
        return `Correlation (${var1} vs ${var2}): <b>${params.value[2]}</b>`;
      }
    },
    grid: {
      height: '75%',
      top: '10%',
      bottom: '15%'
    },
    xAxis: {
      type: 'category',
      data: variables,
      axisLabel: { color: '#94a3b8', rotate: 25 },
      splitArea: { show: true }
    },
    yAxis: {
      type: 'category',
      data: variables,
      axisLabel: { color: '#94a3b8' },
      splitArea: { show: true }
    },
    visualMap: {
      min: -1,
      max: 1,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: '0%',
      inRange: {
        color: ['#3b82f6', '#1e293b', '#ef4444']
      },
      textStyle: { color: '#94a3b8' }
    },
    series: [
      {
        name: 'Process Variable Correlation',
        type: 'heatmap',
        data: data,
        label: {
          show: true,
          color: '#ffffff',
          fontSize: 10,
          formatter: (p: any) => p.value[2].toFixed(2)
        },
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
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
