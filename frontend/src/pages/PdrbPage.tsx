import { useState, useMemo } from 'react';
import { motion } from 'framer-motion';
import { BarChart3 } from 'lucide-react';
import TrendChart from '../components/TrendChart';
import DataTable from '../components/DataTable';
import SectorPieChart from '../components/SectorPieChart';
import SearchableSelect from '../components/SearchableSelect';
import { useProvinsi, useSektor, useTrend, usePdrbSektor } from '../lib/hooks';
import { api } from '../lib/api';
import { useQuery } from '@tanstack/react-query';

const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];

export default function PdrbPage() {
  const provList = useProvinsi();
  const sektorList = useSektor();

  const [provinsi, setProvinsi] = useState<number>(1);
  const [sektor, setSektor] = useState<number | undefined>(undefined);
  const [tahun, setTahun] = useState<number>(2022);

  const provOptionList = useMemo(function() {
    return (provList.data ?? []).map(function(p) { return { id: p.id_provinsi, label: p.nama_provinsi }; });
  }, [provList.data]);

  const yearOptionList = useMemo(function() {
    return years.map(function(t) { return { id: t, label: String(t) }; });
  }, []);

  const sektorOptionList = useMemo(function() {
    return (sektorList.data ?? [])
      .filter(function(s) { return s.id_sektor > 0; })
      .map(function(s) { return { id: s.id_sektor, label: s.nama_sektor }; });
  }, [sektorList.data]);

  const trend = useTrend('PDRB', provinsi, sektor);
  const sektorBreakdown = usePdrbSektor(provinsi, tahun);

  const detail = useQuery({
    queryKey: ['detail-pdrb', provinsi, sektor, tahun],
    queryFn: function() { return api.indikator.pdrb({ provinsi, sektor, tahun }); },
    refetchOnWindowFocus: false,
  });

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-blue flex items-center justify-center shadow-lg shadow-blue-500/20">
          <BarChart3 className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Produk Domestik Regional Bruto (PDRB)</h2>
          <p className="text-xs text-slate-400">Nilai dan komposisi PDRB per sektor lapangan usaha</p>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="rounded-2xl p-5 glass"
      >
        <div className="flex items-center gap-2 mb-4">
          <BarChart3 className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-white">Filter</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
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
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Sektor (Tren)</label>
            <SearchableSelect
              items={sektorOptionList}
              selected={sektor}
              onChange={function(v) { setSektor(v as number | undefined); }}
              placeholder="Semua Sektor"
            />
          </div>
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <TrendChart
          data={trend.data?.[0]?.data}
          isLoading={trend.isLoading}
          satuan="Miliar Rupiah"
          indikator="PDRB"
          provinsi={provList.data?.find(function(p) { return p.id_provinsi === provinsi; })?.nama_provinsi ?? ''}
          sektor={sektorList.data?.find(function(s) { return s.id_sektor === sektor; })?.nama_sektor}
        />
        <SectorPieChart
          data={sektorBreakdown.data?.data}
          isLoading={sektorBreakdown.isLoading}
          provinsi={sektorBreakdown.data?.provinsi ?? ''}
          tahun={tahun}
          onSektorClick={function(id) { setSektor(id === sektor ? undefined : id); }}
        />
      </div>

      <DataTable data={detail.data} isLoading={detail.isLoading} />
    </div>
  );
}
