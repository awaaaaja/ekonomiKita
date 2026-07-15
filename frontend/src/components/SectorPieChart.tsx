import { motion } from 'framer-motion';
import {
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend,
} from 'recharts';
import { PieChart as PieIcon } from 'lucide-react';
import type { SektorBreakdown } from '../types';

const COLORS = [
  '#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6',
  '#ec4899', '#14b8a6', '#f97316', '#06b6d4', '#84cc16',
  '#6366f1', '#d946ef', '#0ea5e9', '#22c55e', '#eab308',
];

interface Props {
  data?: SektorBreakdown[];
  isLoading: boolean;
  provinsi: string;
  tahun: number;
  onSektorClick?: (id: number) => void;
}

const RADIAN = Math.PI / 180;
const renderCustomLabel = ({
  cx, cy, midAngle, innerRadius, outerRadius, percent,
}: {
  cx: number; cy: number; midAngle: number; innerRadius: number; outerRadius: number; percent: number;
}) => {
  if (percent < 0.05) return null;
  const radius = innerRadius + (outerRadius - innerRadius) * 1.4;
  const x = cx + radius * Math.cos(-midAngle * RADIAN);
  const y = cy + radius * Math.sin(-midAngle * RADIAN);
  return (
    <text x={x} y={y} fill="#94a3b8" fontSize={10} textAnchor="middle" dominantBaseline="central">
      {(percent * 100).toFixed(0)}%
    </text>
  );
};

export default function SectorPieChart({ data, isLoading, provinsi, tahun, onSektorClick }: Props) {
  if (isLoading) {
    return (
      <div className="rounded-2xl p-5 glass">
        <div className="h-6 w-48 bg-white/5 rounded animate-pulse mb-4" />
        <div className="h-64 bg-white/5 rounded-full animate-pulse mx-auto w-64" />
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-2xl p-5 glass text-center py-12">
        <PieIcon className="w-8 h-8 text-slate-600 mx-auto mb-3" />
        <p className="text-slate-400 text-sm">Pilih provinsi dan tahun untuk melihat komposisi sektor</p>
      </div>
    );
  }

  const chartData = data.map((d) => ({
    name: d.nama_sektor.length > 25 ? d.nama_sektor.slice(0, 25) + '...' : d.nama_sektor,
    value: d.nilai,
    id: d.id_sektor,
  }));

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center justify-between mb-1">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-purple-400" />
          <h3 className="text-sm font-medium text-white">Komposisi PDRB per Sektor</h3>
        </div>
        <span className="text-xs text-slate-400">{provinsi} — {tahun}</span>
      </div>
      <p className="text-xs text-slate-500 mb-4">Klik sektor untuk filter detail</p>

      <ResponsiveContainer width="100%" height={340}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={110}
            dataKey="value"
            labelLine={false}
            label={renderCustomLabel}
            onClick={(entry) => onSektorClick?.(entry.id)}
            style={{ cursor: 'pointer' }}
          >
            {chartData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} fillOpacity={0.85} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              background: 'rgba(15,23,42,0.95)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
              fontSize: '13px',
            }}
            formatter={(value: number) => [value.toLocaleString(), 'Nilai']}
          />
          <Legend
            wrapperStyle={{ fontSize: '10px', color: '#94a3b8' }}
            iconSize={8}
          />
        </PieChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
