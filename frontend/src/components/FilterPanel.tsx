import { motion } from 'framer-motion';
import { Filter, ChevronDown } from 'lucide-react';
import { useState, useRef, useEffect } from 'react';
import type { Provinsi, Sektor } from '../types';

function Select<T extends { id_provinsi: number } | { id_sektor: number }>({
  items,
  value,
  onChange,
  placeholder,
  labelKey,
  idKey,
}: {
  items: T[];
  value: number | undefined;
  onChange: (v: number | undefined) => void;
  placeholder: string;
  labelKey: keyof T;
  idKey: keyof T;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const selected = items.find((i) => i[idKey] === value);

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between gap-2 px-4 py-2.5 rounded-xl bg-white/5 border border-white/10 hover:border-white/20 text-sm transition-all"
      >
        <span className={selected ? 'text-white' : 'text-slate-500'}>
          {selected ? String(selected[labelKey]) : placeholder}
        </span>
        <ChevronDown className={`w-3.5 h-3.5 text-slate-400 transition-transform ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && (
        <motion.div
          initial={{ opacity: 0, y: -4 }}
          animate={{ opacity: 1, y: 0 }}
          className="absolute z-50 mt-1 w-full max-h-48 overflow-y-auto rounded-xl bg-navy-900 border border-white/10 shadow-xl"
        >
          <button
            onClick={() => { onChange(undefined); setOpen(false); }}
            className="w-full px-4 py-2 text-left text-sm text-slate-400 hover:bg-white/5 transition-colors"
          >
            Semua
          </button>
          {items.map((item) => (
            <button
              key={String(item[idKey])}
              onClick={() => { onChange(item[idKey] as number); setOpen(false); }}
              className={`w-full px-4 py-2 text-left text-sm transition-colors ${
                value === item[idKey] ? 'bg-emerald-500/10 text-emerald-400' : 'text-white hover:bg-white/5'
              }`}
            >
              {String(item[labelKey])}
            </button>
          ))}
        </motion.div>
      )}
    </div>
  );
}

export default function FilterPanel({
  provinsi,
  sektor,
  selectedProvinsi,
  selectedSektor,
  selectedIndikator,
  selectedTahun,
  onProvinsiChange,
  onSektorChange,
  onIndikatorChange,
  onTahunChange,
  indikatorList,
  tahunList,
}: {
  provinsi: Provinsi[];
  sektor: Sektor[];
  selectedProvinsi: number | undefined;
  selectedSektor: number | undefined;
  selectedIndikator: string;
  selectedTahun: number | undefined;
  onProvinsiChange: (v: number | undefined) => void;
  onSektorChange: (v: number | undefined) => void;
  onIndikatorChange: (v: string) => void;
  onTahunChange: (v: number | undefined) => void;
  indikatorList: string[];
  tahunList: number[];
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
      className="rounded-2xl p-5 glass"
    >
      <div className="flex items-center gap-2 mb-4">
        <Filter className="w-4 h-4 text-emerald-400" />
        <span className="text-sm font-medium text-white">Filter Data</span>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        <div>
          <label className="block text-xs text-slate-400 mb-1.5">Indikator</label>
          <div className="flex gap-1.5">
            {indikatorList.map((ind) => (
              <button
                key={ind}
                onClick={() => onIndikatorChange(ind)}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  selectedIndikator === ind
                    ? 'bg-emerald-500 text-white shadow-lg shadow-emerald-500/25'
                    : 'bg-white/5 text-slate-400 hover:bg-white/10'
                }`}
              >
                {ind}
              </button>
            ))}
          </div>
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1.5">Provinsi</label>
          <Select
            items={provinsi}
            value={selectedProvinsi}
            onChange={onProvinsiChange}
            placeholder="Pilih Provinsi"
            labelKey="nama_provinsi"
            idKey="id_provinsi"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-400 mb-1.5">Tahun</label>
          <Select
            items={tahunList.map((t) => ({ id_provinsi: t, nama_provinsi: String(t) }))}
            value={selectedTahun}
            onChange={onTahunChange}
            placeholder="Pilih Tahun"
            labelKey="nama_provinsi"
            idKey="id_provinsi"
          />
        </div>
        {selectedIndikator === 'PDRB' && (
          <div>
            <label className="block text-xs text-slate-400 mb-1.5">Sektor</label>
            <Select
              items={sektor.filter((s) => s.id_sektor > 0)}
              value={selectedSektor}
              onChange={onSektorChange}
              placeholder="Pilih Sektor"
              labelKey="nama_sektor"
              idKey="id_sektor"
            />
          </div>
        )}
      </div>
    </motion.div>
  );
}
