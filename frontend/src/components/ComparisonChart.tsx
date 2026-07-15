import { motion } from 'framer-motion';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell,
} from 'recharts';
import { BarChart3 } from 'lucide-react';
import type { ComparisonItem } from '../types';

const COLORS = [
  '#10b981', '#34d399', '#6ee7b7', '#a7f3d0',
  '#facc15', '#fbbf24', '#f59e0b', '#d97706',
  '#3b82f6', '#60a5fa', '#93c5fd', '#a855f7',
  '#c084fc', '#d8b4fe', '#f472b6', '#fb923c',
  '#4ade80', '#22d3ee', '#38bdf8', '#818cf8',
  '#e879f9', '#fbbf24', '#34d399', '#60a5fa',
  '#a78bfa', '#f472b6', '#fb923c', '#4ade80',
  '#22d3ee', '#38bdf8', '#818cf8', '#c084fc',
  '#e879f9', '#fbbf24', '#34d399', '#60a5fa',
  '#a78bfa', '#f472b6',
];

const formatValue = (v: number) => v.toLocaleString();

interface Props {
  data?: ComparisonItem[];
  isLoading: boolean;
  indikator: string;
  tahun: number;
  semester: number;
  satuan: string;
}

export default function ComparisonChart({ data, isLoading, indikator, tahun, semester, satuan }: Props) {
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
        <BarChart3 className="w-8 h-8 text-slate-600 mx-auto mb-3" />
        <p className="text-slate-400 text-sm">Pilih tahun untuk melihat perbandingan</p>
      </div>
    );
  }

  const sorted = [...data].sort((a, b) => b.nilai - a.nilai);
  const top10 = sorted.slice(0, 10).reverse();

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.3 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center justify-between mb-1">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-gold-400" />
          <h3 className="text-sm font-medium text-white">Perbandingan {indikator}</h3>
        </div>
        <span className="text-xs text-slate-400">
          {tahun} Semester {semester} — Top 10
        </span>
      </div>
      <p className="text-xs text-slate-500 mb-4">Satuan: {satuan}</p>

      <ResponsiveContainer width="100%" height={350}>
        <BarChart data={top10} layout="vertical" margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
          <XAxis
            type="number"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={{ stroke: 'rgba(255,255,255,0.1)' }}
            tickLine={false}
            tickFormatter={formatValue}
          />
          <YAxis
            dataKey="nama_provinsi"
            type="category"
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            width={120}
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
          <Bar dataKey="nilai" radius={[0, 6, 6, 0]} barSize={20}>
            {top10.map((_, index) => (
              <Cell key={index} fill={COLORS[index % COLORS.length]} fillOpacity={0.85} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </motion.div>
  );
}
