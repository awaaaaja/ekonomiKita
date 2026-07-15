import { motion } from 'framer-motion';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart,
} from 'recharts';
import { TrendingUp } from 'lucide-react';
import type { TrendItem } from '../types';

interface Props {
  data?: TrendItem[];
  isLoading: boolean;
  satuan: string;
  indikator: string;
  provinsi: string;
  sektor?: string;
}

const formatValue = (v: number) => v.toLocaleString();

export default function TrendChart({ data, isLoading, satuan, indikator, provinsi, sektor }: Props) {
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
        <p className="text-slate-400 text-sm">Pilih provinsi untuk melihat tren</p>
      </div>
    );
  }

  const chartData = data.map((d) => ({
    label: d.periode_label,
    nilai: d.nilai,
    growth: d.pertumbuhan_persen,
  }));

  const minVal = Math.min(...data.map((d) => d.nilai));
  const maxVal = Math.max(...data.map((d) => d.nilai));
  const padding = (maxVal - minVal) * 0.1 || maxVal * 0.1;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center justify-between mb-1">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400" />
          <h3 className="text-sm font-medium text-white">Tren {indikator}</h3>
        </div>
        <span className="text-xs text-slate-400">{provinsi}{sektor && ` - ${sektor}`}</span>
      </div>
      <p className="text-xs text-slate-500 mb-4">Satuan: {satuan}</p>

      <ResponsiveContainer width="100%" height={300}>
        <AreaChart data={chartData} margin={{ top: 5, right: 10, left: 10, bottom: 5 }}>
          <defs>
            <linearGradient id="colorNilai" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
          <XAxis
            dataKey="label"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            domain={[minVal - padding, maxVal + padding]}
            tickFormatter={formatValue}
          />
          <Tooltip
            contentStyle={{
              background: 'rgba(15,23,42,0.95)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
              fontSize: '13px',
            }}
            labelStyle={{ color: '#94a3b8', marginBottom: 4 }}
            formatter={(value: number) => [formatValue(value), indikator]}
          />
          <Area
            type="monotone"
            dataKey="nilai"
            stroke="#10b981"
            strokeWidth={2.5}
            fill="url(#colorNilai)"
            dot={{ r: 4, fill: '#10b981', stroke: '#0f172a', strokeWidth: 2 }}
            activeDot={{ r: 6, fill: '#34d399', stroke: '#0f172a', strokeWidth: 2 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
