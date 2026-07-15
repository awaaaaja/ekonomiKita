import { useState } from 'react';
import { motion } from 'framer-motion';
import { Map as MapIcon } from 'lucide-react';
import ChoroplethMap from '../components/ChoroplethMap';
import SearchableSelect from '../components/SearchableSelect';
import { useComparison } from '../lib/hooks';

const years = [2020, 2021, 2022, 2023, 2024, 2025, 2026];
const indikatorList = ['TPT', 'UMP', 'PDRB'];

const INDICATOR_META: Record<string, { label: string; satuan: string }> = {
  TPT: { label: 'Tingkat Pengangguran Terbuka', satuan: 'Persen' },
  UMP: { label: 'Upah Minimum Provinsi', satuan: 'Rupiah' },
  PDRB: { label: 'Produk Domestik Regional Bruto', satuan: 'Miliar Rupiah' },
};

export default function PetaPage() {
  const [indikator, setIndikator] = useState('TPT');
  const [tahun, setTahun] = useState(2022);

  const comparison = useComparison(indikator, tahun, 2);

  const yearOptionList = years.map(function(t) { return { id: t, label: String(t) }; });

  return (
    <div className="space-y-6">
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center gap-3"
      >
        <div className="w-8 h-8 rounded-xl gradient-purple flex items-center justify-center shadow-lg shadow-purple-500/20">
          <MapIcon className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-white">Peta Indikator Ekonomi</h2>
          <p className="text-xs text-slate-400">
            {INDICATOR_META[indikator]?.label ?? indikator}
          </p>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="rounded-2xl p-5 glass"
      >
        <div className="flex items-center gap-2 mb-4">
          <MapIcon className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-white">Filter</span>
        </div>
        <div className="flex flex-wrap gap-3">
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Indikator</label>
            <div className="flex gap-1.5">
              {indikatorList.map(function(ind) {
                return (
                  <button
                    key={ind}
                    onClick={function() { setIndikator(ind); }}
                    className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                      indikator === ind
                        ? 'bg-emerald-500 text-white shadow-lg shadow-emerald-500/25'
                        : 'bg-white/5 text-slate-400 hover:bg-white/10'
                    }`}
                  >
                    {ind}
                  </button>
                );
              })}
            </div>
          </div>
          <div className="w-40">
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

      <ChoroplethMap
        data={comparison.data?.data}
        isLoading={comparison.isLoading}
        indikator={indikator}
        tahun={tahun}
        satuan={INDICATOR_META[indikator]?.satuan ?? ''}
        onProvinsiClick={function(id) {
          console.log('Provinsi clicked:', id);
        }}
      />
    </div>
  );
}
