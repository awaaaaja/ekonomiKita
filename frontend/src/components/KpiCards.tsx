import { motion } from 'framer-motion';
import { TrendingUp, Wallet, BarChart3, Target } from 'lucide-react';
import { useKpi } from '../lib/hooks';

const formatRupiah = (v: number) =>
  `Rp${(v / 1_000_000).toFixed(1)}Jt`;

const cards = [
  {
    label: 'UMP Tertinggi',
    icon: Wallet,
    color: 'gradient-green',
    valueKey: 'ump_tertinggi_nilai' as const,
    labelKey: 'ump_tertinggi' as const,
    format: formatRupiah,
    suffix: '',
  },
  {
    label: 'TPT Nasional Terbaru',
    icon: TrendingUp,
    color: 'gradient-gold',
    valueKey: 'tpt_nasional_terbaru' as const,
    labelKey: 'tpt_nasional_tahun' as const,
    format: (v: number) => `${v.toFixed(1)}%`,
    suffix: '',
  },
  {
    label: 'Sektor Dominan PDRB',
    icon: Target,
    color: 'gradient-purple',
    valueKey: 'sektor_dominan_nilai' as const,
    labelKey: 'sektor_dominan' as const,
    format: (v: number) => v.toLocaleString(),
    suffix: 'M',
  },
  {
    label: 'Total PDRB',
    icon: BarChart3,
    color: 'gradient-blue',
    valueKey: 'total_pdrb' as const,
    labelKey: null,
    format: (v: number) => `${(v / 1_000_000).toFixed(1)}T`,
    suffix: '',
  },
];

export default function KpiCards() {
  const { data, isLoading } = useKpi();

  if (isLoading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 rounded-2xl bg-white/5 animate-pulse" />
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, i) => {
        const val = data?.[card.valueKey];
        return (
          <motion.div
            key={card.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08, duration: 0.4, ease: 'easeOut' }}
            className="relative overflow-hidden rounded-2xl p-5 glass hover:glass-dark transition-all duration-300 group cursor-default"
          >
            <div className={`absolute inset-0 opacity-5 ${card.color} rounded-2xl`} />
            <div className="relative z-10">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
                  {card.label}
                </span>
                <div className={`w-9 h-9 rounded-xl ${card.color} flex items-center justify-center shadow-lg opacity-80 group-hover:opacity-100 transition-opacity`}>
                  <card.icon className="w-4 h-4 text-white" />
                </div>
              </div>
              <div className="text-2xl font-bold tracking-tight text-white">
                {val !== null && val !== undefined ? card.format(val) : '-'}
              </div>
              {card.labelKey && data?.[card.labelKey] && (
                <div className="text-xs text-slate-400 mt-1">
                  {card.label === 'UMP Tertinggi' && data?.[card.labelKey]}
                  {card.label === 'TPT Nasional Terbaru' && `Tahun ${data?.[card.labelKey]}`}
                  {card.label === 'Sektor Dominan PDRB' && data?.[card.labelKey]}
                  {card.label === 'Sektor Dominan PDRB' && data?.sektor_dominan_provinsi && ` — ${data.sektor_dominan_provinsi}`}
                </div>
              )}
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
