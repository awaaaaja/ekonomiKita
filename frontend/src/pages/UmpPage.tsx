import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import { Wallet } from 'lucide-react';
import TrendChart from '../components/TrendChart';
import ComparisonChart from '../components/ComparisonChart';
import DataTable from '../components/DataTable';
import SearchableSelect from '../components/SearchableSelect';
import { useProvinsi, useTrend, useComparison } from '../lib/hooks';
import { api } from '../lib/api';
import { useQuery } from '@tanstack/react-query';

const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];

export default function UmpPage() {
  const provList = useProvinsi();
  const [provinsi, setProvinsi] = useState<number>(1);
  const [tahun, setTahun] = useState<number>(2022);

  const provOptionList = useMemo(function() {
    return (provList.data ?? []).map(function(p) { return { id: p.id_provinsi, label: p.nama_provinsi }; });
  }, [provList.data]);

  const yearOptionList = useMemo(function() {
    return years.map(function(t) { return { id: t, label: String(t) }; });
  }, []);

  const trend = useTrend('UMP', provinsi);
  const comparison = useComparison('UMP', tahun, 2);

  const detail = useQuery({
    queryKey: ['detail-ump', provinsi, tahun],
    queryFn: function() { return api.indikator.ump({ provinsi, tahun }); },
    refetchOnWindowFocus: false,
  });

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-green flex items-center justify-center shadow-lg shadow-emerald-500/20">
          <Wallet className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Upah Minimum Provinsi (UMP)</h2>
          <p className="text-xs text-slate-400">Perbandingan UMP antar provinsi di Indonesia</p>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="rounded-2xl p-5 glass"
      >
        <div className="flex items-center gap-2 mb-4">
          <Wallet className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-white">Filter</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Provinsi</label>
            <SearchableSelect
              items={provOptionList}
              selected={provinsi}
              onChange={function(v) { setProvinsi(v as number); }}
              placeholder="Pilih Provinsi"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Tahun</label>
            <SearchableSelect
              items={yearOptionList}
              selected={tahun}
              onChange={function(v) { setTahun(v as number); }}
              placeholder="Pilih Tahun"
            />
          </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TrendChart
          data={trend.data?.[0]?.data}
          isLoading={trend.isLoading}
          satuan="Rupiah"
          indikator="UMP"
          provinsi={provList.data?.find(function(p) { return p.id_provinsi === provinsi; })?.nama_provinsi ?? ''}
        />
        <ComparisonChart
          data={comparison.data?.data}
          isLoading={comparison.isLoading}
          indikator="UMP"
          tahun={tahun}
          semester={2}
          satuan="Rupiah"
        />
      </div>

      <DataTable data={detail.data} isLoading={detail.isLoading} />
    </div>
  );
}
