import { useState, useCallback, useEffect } from 'react';
import type { FilterState } from '../types';

function getParams(): Record<string, string> {
  const params: Record<string, string> = {};
  const search = window.location.search.slice(1);
  if (!search) return params;
  for (const part of search.split('&')) {
    const [k, v] = part.split('=');
    if (k && v) params[decodeURIComponent(k)] = decodeURIComponent(v);
  }
  return params;
}

export function useFilterState(defaults?: Partial<FilterState>): {
  filters: FilterState;
  setIndikator: (v: string) => void;
  setProvinsi: (v: number | undefined) => void;
  setTahun: (v: number | undefined) => void;
  setSektor: (v: number | undefined) => void;
  setProvinsiMulti: (v: number[]) => void;
  setFilters: (f: Partial<FilterState>) => void;
} {
  const params = getParams();

  const [filters, setFiltersRaw] = useState<FilterState>({
    indikator: params.indikator || defaults?.indikator || 'TPT',
    provinsi: params.provinsi ? Number(params.provinsi) : defaults?.provinsi || 1,
    tahun: params.tahun ? Number(params.tahun) : defaults?.tahun || 2022,
    sektor: params.sektor ? Number(params.sektor) : defaults?.sektor || undefined,
    provinsiMulti: params.provinsiMulti
      ? params.provinsiMulti.split(',').map(Number)
      : defaults?.provinsiMulti || [1, 2, 3],
  });

  const updateURL = useCallback((f: FilterState) => {
    const q = new URLSearchParams();
    if (f.indikator !== 'TPT') q.set('indikator', f.indikator);
    if (f.provinsi) q.set('provinsi', String(f.provinsi));
    if (f.tahun) q.set('tahun', String(f.tahun));
    if (f.sektor) q.set('sektor', String(f.sektor));
    if (f.provinsiMulti.length > 0 && f.provinsiMulti.join(',') !== '1,2,3')
      q.set('provinsiMulti', f.provinsiMulti.join(','));
    const qs = q.toString();
    const url = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, '', url);
  }, []);

  const setFilters = useCallback(
    (partial: Partial<FilterState>) => {
      setFiltersRaw((prev) => {
        const next = { ...prev, ...partial };
        updateURL(next);
        return next;
      });
    },
    [updateURL],
  );

  return {
    filters,
    setIndikator: (v: string) => setFilters({ indikator: v, sektor: undefined }),
    setProvinsi: (v: number | undefined) => setFilters({ provinsi: v }),
    setTahun: (v: number | undefined) => setFilters({ tahun: v }),
    setSektor: (v: number | undefined) => setFilters({ sektor: v }),
    setProvinsiMulti: (v: number[]) => setFilters({ provinsiMulti: v }),
    setFilters,
  };
}
