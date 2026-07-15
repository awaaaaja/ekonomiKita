import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell, Legend,
} from 'recharts';
import { TrendingUp } from 'lucide-react';
import type { GrowthDistribution } from '../types';

interface Props {
  data?: GrowthDistribution[];
  isLoading: boolean;
  indikator: string;
}

export default function GrowthBarChart({ data, isLoading, indikator }: Props) {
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
        <p className="text-slate-400 text-sm">Data pertumbuhan belum tersedia</p>
      </div>
    );
  }

  const chartData = data.map((d) => ({
    tahun: String(d.tahun),
    positif: d.positif,
    negatif: d.negatif,
    rata_rata: d.rata_rata ? Number(d.rata_rata.toFixed(2)) : 0,
  }));

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center gap-2 mb-1">
        <div className="w-2 h-2 rounded-full bg-gold-400" />
        <h3 className="text-sm font-medium text-white">Distribusi Pertumbuhan {indikator}</h3>
      </div>
      <p className="text-xs text-slate-500 mb-4">Jumlah provinsi dengan pertumbuhan positif vs negatif</p>

      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={chartData} margin={{ top: 5, right: 10, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
          <XAxis
            dataKey="tahun"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            allowDecimals={false}
          />
          <Tooltip
            contentStyle={{
              background: 'rgba(15,23,42,0.95)',
              border: '1px solid rgba(255,255,255,0.1)',
              borderRadius: '12px',
              fontSize: '13px',
            }}
          />
          <Legend wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }} />
          <Bar dataKey="positif" name="Positif" stackId="a" radius={[4, 0, 0, 0]} fill="#10b981" />
          <Bar dataKey="negatif" name="Negatif" stackId="a" radius={[0, 4, 0, 0]} fill="#ef4444" />
        </BarChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
