import { motion } from 'framer-motion';
import { BarChart3, MapPin, Clock, Database } from 'lucide-react';
import { useEffect, useState } from 'react';

function AnimatedNumber({ value, suffix = '' }: { value: number; suffix?: string }) {
  const [display, setDisplay] = useState(0);
  useEffect(() => {
    let start = 0;
    const duration = 80;
    const step = Math.max(1, Math.floor(value / duration));
    const timer = setInterval(() => {
      start += step;
      if (start >= value) {
        setDisplay(value);
        clearInterval(timer);
      } else {
        setDisplay(start);
      }
    }, 16);
    return () => clearInterval(timer);
  }, [value]);
  return <span>{display.toLocaleString()}{suffix}</span>;
}

const cards = [
  { label: 'Total Provinsi', icon: MapPin, color: 'gradient-green', valueKey: 'total_provinsi' as const, suffix: '' },
  { label: 'Rentang Tahun', icon: Clock, color: 'gradient-blue', valueKey: 'rentang_tahun' as const, suffix: '' },
  { label: 'Indikator', icon: BarChart3, color: 'gradient-purple', valueKey: 'indikator_tersedia' as const, suffix: '' },
  { label: 'Total Record', icon: Database, color: 'gradient-gold', valueKey: 'total_record' as const, suffix: '' },
];

interface Summary {
  total_provinsi: number;
  rentang_tahun: string;
  indikator_tersedia: string[];
  total_record: number;
}

export default function SummaryCards({ data, isLoading }: { data?: Summary; isLoading: boolean }) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="h-28 rounded-2xl bg-white/5 animate-pulse" />
        ))}
      </div>
    );
  }

  const values: Record<string, string | number> = {
    total_provinsi: data?.total_provinsi ?? 0,
    rentang_tahun: data?.rentang_tahun ?? '-',
    indikator_tersedia: data?.indikator_tersedia?.join(', ') ?? '-',
    total_record: data?.total_record ?? 0,
  };

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, i) => (
        <motion.div
          key={card.label}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.08, duration: 0.4, ease: 'easeOut' }}
          className="relative overflow-hidden rounded-2xl p-5 glass hover:glass-dark transition-all duration-300 group cursor-default"
        >
          <div className={`absolute inset-0 opacity-5 ${card.color} rounded-2xl`} />
          <div className="relative z-10">
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">
                {card.label}
              </span>
              <div className={`w-9 h-9 rounded-xl ${card.color} flex items-center justify-center shadow-lg opacity-80 group-hover:opacity-100 transition-opacity`}>
                <card.icon className="w-4 h-4 text-white" />
              </div>
            </div>
            <div className="text-2xl font-bold tracking-tight text-white">
              {typeof values[card.valueKey] === 'number' ? (
                <AnimatedNumber value={values[card.valueKey] as number} suffix={card.suffix} />
              ) : (
                values[card.valueKey]
              )}
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  );
}
