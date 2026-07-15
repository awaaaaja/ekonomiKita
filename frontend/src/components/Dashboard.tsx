import { useState } from 'react';
import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';
import SummaryCards from './SummaryCards';
import FilterPanel from './FilterPanel';
import TrendChart from './TrendChart';
import ComparisonChart from './ComparisonChart';
import DataTable from './DataTable';
import { useSummary, useProvinsi, useSektor, useTrend, useComparison } from '../lib/hooks';
import { api } from '../lib/api';
import { useQuery } from '@tanstack/react-query';

const INDICATOR_META: Record<string, { label: string; satuan: string; icon: string }> = {
  TPT: { label: 'Tingkat Pengangguran Terbuka', satuan: 'Persen', icon: '📊' },
  UMP: { label: 'Upah Minimum Provinsi', satuan: 'Rupiah', icon: '💰' },
  PDRB: { label: 'Produk Domestik Regional Bruto', satuan: 'Miliar Rupiah', icon: '📈' },
};

export default function Dashboard() {
  const [indikator, setIndikator] = useState('TPT');
  const [provinsi, setProvinsi] = useState<number | undefined>(1);
  const [sektor, setSektor] = useState<number | undefined>(undefined);
  const [tahun, setTahun] = useState<number | undefined>(2022);

  const summary = useSummary();
  const provList = useProvinsi();
  const sektorList = useSektor();
  const trend = useTrend(indikator, provinsi ?? 0, sektor);
  const comparison = useComparison(indikator, tahun ?? 2022, 2);

  const detailQuery = useQuery({
    queryKey: ['detail', indikator, provinsi, sektor, tahun],
    queryFn: () => {
      if (indikator === 'TPT') return api.indikator.tpt({ provinsi, tahun });
      if (indikator === 'UMP') return api.indikator.ump({ provinsi, tahun });
      return api.indikator.pdrb({ provinsi, sektor, tahun });
    },
    enabled: true,
    refetchOnWindowFocus: false,
  });

  const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-green flex items-center justify-center shadow-lg shadow-emerald-500/20">
          <Sparkles className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Dashboard Ekonomi Indonesia</h2>
          <p className="text-xs text-slate-400">
            {INDICATOR_META[indikator]?.label ?? indikator}
          </p>
        </div>
      </motion.div>

      <SummaryCards data={summary.data} isLoading={summary.isLoading} />

      <FilterPanel
        provinsi={provList.data ?? []}
        sektor={sektorList.data ?? []}
        selectedProvinsi={provinsi}
        selectedSektor={sektor}
        selectedIndikator={indikator}
        selectedTahun={tahun}
        onProvinsiChange={setProvinsi}
        onSektorChange={setSektor}
        onIndikatorChange={(v) => { setIndikator(v); setSektor(undefined); }}
        onTahunChange={setTahun}
        indikatorList={['TPT', 'UMP', 'PDRB']}
        tahunList={years}
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TrendChart
          data={trend.data?.[0]?.data}
          isLoading={trend.isLoading}
          satuan={INDICATOR_META[indikator]?.satuan ?? ''}
          indikator={indikator}
          provinsi={provList.data?.find((p) => p.id_provinsi === provinsi)?.nama_provinsi ?? ''}
          sektor={sektorList.data?.find((s) => s.id_sektor === sektor)?.nama_sektor}
        />
        <ComparisonChart
          data={comparison.data?.data}
          isLoading={comparison.isLoading}
          indikator={indikator}
          tahun={tahun ?? 2022}
          semester={2}
          satuan={INDICATOR_META[indikator]?.satuan ?? ''}
        />
      </div>

      <DataTable data={detailQuery.data} isLoading={detailQuery.isLoading} />
    </div>
  );
}
