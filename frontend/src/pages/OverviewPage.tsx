import { motion } from 'framer-motion';
import { LayoutDashboard, TrendingUp, Wallet, BarChart3 } from 'lucide-react';
import SummaryCards from '../components/SummaryCards';
import KpiCards from '../components/KpiCards';
import GrowthBarChart from '../components/GrowthBarChart';
import { useSummary, useGrowthDistribution } from '../lib/hooks';

export default function OverviewPage() {
  const summary = useSummary();
  const tptGrowth = useGrowthDistribution('TPT');
  const umpGrowth = useGrowthDistribution('UMP');

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-green flex items-center justify-center shadow-lg shadow-emerald-500/20">
          <LayoutDashboard className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Ringkasan Ekonomi Indonesia</h2>
          <p className="text-xs text-slate-400">Overview indikator utama ekonomi makro</p>
        </div>
      </motion.div>

      <SummaryCards data={summary.data} isLoading={summary.isLoading} />
      <KpiCards />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <GrowthBarChart data={tptGrowth.data} isLoading={tptGrowth.isLoading} indikator="TPT" />
        <GrowthBarChart data={umpGrowth.data} isLoading={umpGrowth.isLoading} indikator="UMP" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="grid grid-cols-1 sm:grid-cols-3 gap-4"
      >
        {[
          { icon: TrendingUp, label: 'TPT', desc: 'Tingkat Pengangguran Terbuka', color: 'from-amber-500 to-orange-500' },
          { icon: Wallet, label: 'UMP', desc: 'Upah Minimum Provinsi', color: 'from-emerald-500 to-teal-500' },
          { icon: BarChart3, label: 'PDRB', desc: 'Produk Domestik Regional Bruto', color: 'from-blue-500 to-indigo-500' },
        ].map((item, i) => (
          <div key={item.label} className="rounded-2xl p-5 glass hover:glass-dark transition-all duration-300">
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${item.color} flex items-center justify-center mb-3`}>
              <item.icon className="w-5 h-5 text-white" />
            </div>
            <h3 className="text-lg font-bold text-white">{item.label}</h3>
            <p className="text-xs text-slate-400">{item.desc}</p>
          </div>
        ))}
      </motion.div>
    </div>
  );
}
