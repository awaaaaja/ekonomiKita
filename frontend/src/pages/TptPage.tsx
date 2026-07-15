import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp } from 'lucide-react';
import TrendChart from '../components/TrendChart';
import ComparisonChart from '../components/ComparisonChart';
import MultiLineChart from '../components/MultiLineChart';
import DataTable from '../components/DataTable';
import SearchableSelect from '../components/SearchableSelect';
import { useProvinsi, useTrend, useComparison, useTrendMulti } from '../lib/hooks';
import { api } from '../lib/api';
import { useQuery } from '@tanstack/react-query';
import type { FilterState } from '../types';

const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];

export default function TptPage() {
  const provList = useProvinsi();

  const [provinsi, setProvinsi] = useState<number>(1);
  const [tahun, setTahun] = useState<number>(2022);
  const [provinsiMulti, setProvinsiMulti] = useState<number[]>([1, 2, 11, 12, 15]);

  const provOptionList = useMemo(() =>
    (provList.data ?? []).map(function(p) { return { id: p.id_provinsi, label: p.nama_provinsi }; }),
    [provList.data],
  );
  const yearOptionList = useMemo(() =>
    years.map(function(t) { return { id: t, label: String(t) }; }),
    [],
  );

  const trend = useTrend('TPT', provinsi);
  const comparison = useComparison('TPT', tahun, 2);
  const trendMulti = useTrendMulti('TPT', provinsiMulti);

  const detail = useQuery({
    queryKey: ['detail-tpt', provinsi, tahun],
    queryFn: function() { return api.indikator.tpt({ provinsi, tahun }); },
    refetchOnWindowFocus: false,
  });

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-gold flex items-center justify-center shadow-lg shadow-amber-500/20">
          <TrendingUp className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Tingkat Pengangguran Terbuka (TPT)</h2>
          <p className="text-xs text-slate-400">Persentase pengangguran per provinsi</p>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="rounded-2xl p-5 glass"
      >
        <div className="flex items-center gap-2 mb-4">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-white">Filter & Kontrol</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Provinsi (Detail)</label>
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
          <div className="lg:col-span-2">
            <label className="block text-xs text-slate-400 mb-1.5">Provinsi (Multi-Perbandingan)</label>
            <SearchableSelect
              items={provOptionList}
              selected={provinsiMulti}
              onChange={function(v) { setProvinsiMulti(v as number[]); }}
              placeholder="Pilih beberapa provinsi"
              multiple
            />
          </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TrendChart
          data={trend.data?.[0]?.data}
          isLoading={trend.isLoading}
          satuan="Persen"
          indikator="TPT"
          provinsi={provList.data?.find(function(p) { return p.id_provinsi === provinsi; })?.nama_provinsi ?? ''}
        />
        <ComparisonChart
          data={comparison.data?.data}
          isLoading={comparison.isLoading}
          indikator="TPT"
          tahun={tahun}
          semester={2}
          satuan="Persen"
        />
      </div>

      <MultiLineChart
        data={trendMulti.data}
        isLoading={trendMulti.isLoading}
        indikator="TPT"
        satuan="Persen"
        onProvinsiClick={function(p) {
          const prov = provList.data?.find(function(x) { return x.nama_provinsi === p; });
          if (prov) setProvinsi(prov.id_provinsi);
        }}
      />

      <DataTable data={detail.data} isLoading={detail.isLoading} />
    </div>
  );
}
