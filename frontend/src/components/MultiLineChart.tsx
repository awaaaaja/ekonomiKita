import { motion } from 'framer-motion';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
} from 'recharts';
import { TrendingUp } from 'lucide-react';
import type { MultiTrendItem } from '../types';

const LINE_COLORS = [
  '#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6',
  '#ec4899', '#14b8a6', '#f97316', '#06b6d4', '#84cc16',
];

interface Props {
  data?: MultiTrendItem[];
  isLoading: boolean;
  indikator: string;
  satuan: string;
  onProvinsiClick?: (provinsi: string) => void;
}

export default function MultiLineChart({ data, isLoading, indikator, satuan, onProvinsiClick }: Props) {
  if (isLoading) {
    return (
      <div className="rounded-2xl p-5 glass">
        <div className="h-6 w-48 bg-white/5 rounded animate-pulse mb-4" />
        <div className="h-64 bg-white/5 rounded animate-pulse" />
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-2xl p-5 glass text-center py-12">
        <TrendingUp className="w-8 h-8 text-slate-600 mx-auto mb-3" />
        <p className="text-slate-400 text-sm">Pilih provinsi untuk membandingkan tren</p>
      </div>
    );
  }

  const allLabels = [...new Set(data.flatMap((d) => d.data.map((t) => t.periode_label)))].sort();

  const chartData = allLabels.map((label) => {
    const point: Record<string, string | number> = { label };
    for (const prov of data) {
      const item = prov.data.find((t) => t.periode_label === label);
      point[prov.provinsi] = item?.nilai ?? null;
    }
    return point;
  });

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center gap-2 mb-1">
        <div className="w-2 h-2 rounded-full bg-blue-400" />
        <h3 className="text-sm font-medium text-white">Perbandingan {indikator} Multi-Provinsi</h3>
      </div>
      <p className="text-xs text-slate-500 mb-4">Satuan: {satuan} — Klik legenda untuk toggle provinsi</p>

      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={chartData} margin={{ top: 5, right: 10, left: 10, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis
            dataKey="label"
            tick={{ fill: '#94a3b8', fontSize: 10 }}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            tickFormatter={(v: number) => v.toLocaleString()}
          />
          <Tooltip
            contentStyle={{
              background: 'rgba(15,23,42,0.95)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
              fontSize: '13px',
            }}
            labelStyle={{ color: '#94a3b8', marginBottom: 4 }}
          />
          <Legend
            wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }}
            onClick={(e) => {
              if (onProvinsiClick && typeof e.value === 'string') {
                onProvinsiClick(e.value);
              }
            }}
          />
          {data.map((prov, i) => (
            <Line
              key={prov.provinsi}
              type="monotone"
              dataKey={prov.provinsi}
              stroke={LINE_COLORS[i % LINE_COLORS.length]}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4 }}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
