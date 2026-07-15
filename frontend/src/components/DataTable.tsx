import { motion } from 'framer-motion';
import { Table } from 'lucide-react';
import type { EkonomiData } from '../types';

interface Props {
  data?: EkonomiData[];
  isLoading: boolean;
}

export default function DataTable({ data, isLoading }: Props) {
  if (isLoading) {
    return (
      <div className="rounded-2xl p-5 glass">
        <div className="h-6 w-48 bg-white/5 rounded animate-pulse mb-4" />
        <div className="space-y-2">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="h-10 bg-white/5 rounded animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-2xl p-5 glass text-center py-12">
        <Table className="w-8 h-8 text-slate-600 mx-auto mb-3" />
        <p className="text-slate-400 text-sm">Tidak ada data</p>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.35 }}
      className="rounded-2xl p-5 glass overflow-hidden"
    >
      <div className="flex items-center gap-2 mb-4">
        <div className="w-2 h-2 rounded-full bg-blue-400" />
        <h3 className="text-sm font-medium text-white">Data Detail</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-white/5">
              <th className="text-left py-2.5 px-3 text-slate-400 font-medium text-xs uppercase tracking-wider">Provinsi</th>
              <th className="text-left py-2.5 px-3 text-slate-400 font-medium text-xs uppercase tracking-wider">Indikator</th>
              <th className="text-left py-2.5 px-3 text-slate-400 font-medium text-xs uppercase tracking-wider">Periode</th>
              <th className="text-right py-2.5 px-3 text-slate-400 font-medium text-xs uppercase tracking-wider">Nilai</th>
              <th className="text-right py-2.5 px-3 text-slate-400 font-medium text-xs uppercase tracking-wider">Growth (%)</th>
            </tr>
          </thead>
          <tbody>
            {data.slice(0, 50).map((row, i) => (
              <motion.tr
                key={i}
                initial={{ opacity: 0, x: -8 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.01 }}
                className="border-b border-white/5 hover:bg-white/5 transition-colors"
              >
                <td className="py-2.5 px-3 text-white">{row.nama_provinsi}</td>
                <td className="py-2.5 px-3 text-slate-300">{row.jenis_indikator}</td>
                <td className="py-2.5 px-3 text-slate-300">{row.periode_label}</td>
                <td className="py-2.5 px-3 text-right text-white font-medium">
                  {row.nilai.toLocaleString()}
                </td>
                <td className={`py-2.5 px-3 text-right font-medium ${
                  row.pertumbuhan_persen === null ? 'text-slate-500' :
                  row.pertumbuhan_persen >= 0 ? 'text-emerald-400' : 'text-red-400'
                }`}>
                  {row.pertumbuhan_persen !== null
                    ? `${row.pertumbuhan_persen >= 0 ? '+' : ''}${row.pertumbuhan_persen.toFixed(2)}%`
                    : '-'
                  }
                </td>
              </motion.tr>
            ))}
          </tbody>
        </table>
        {data.length > 50 && (
          <p className="text-center text-xs text-slate-500 py-3">
            Menampilkan 50 dari {data.length} baris
          </p>
        )}
      </div>
    </motion.div>
  );
}
