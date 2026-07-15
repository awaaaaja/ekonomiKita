import { useQuery } from '@tanstack/react-query';
import { api } from './api';

export function useSummary() {
  return useQuery({
    queryKey: ['summary'],
    queryFn: api.dashboard.summary,
    refetchOnWindowFocus: false,
  });
}

export function useKpi() {
  return useQuery({
    queryKey: ['kpi'],
    queryFn: api.dashboard.kpi,
    refetchOnWindowFocus: false,
  });
}

export function useProvinsi() {
  return useQuery({
    queryKey: ['provinsi'],
    queryFn: api.provinsi.list,
    refetchOnWindowFocus: false,
  });
}

export function useSektor() {
  return useQuery({
    queryKey: ['sektor'],
    queryFn: api.sektor.list,
    refetchOnWindowFocus: false,
  });
}

export function useTrend(indikator: string, provinsi: number, sektor?: number) {
  return useQuery({
    queryKey: ['trend', indikator, provinsi, sektor],
    queryFn: () => api.dashboard.trend(indikator, provinsi, sektor),
    enabled: !!indikator && !!provinsi,
    refetchOnWindowFocus: false,
  });
}

export function useTrendMulti(indikator: string, provinsiList: number[]) {
  return useQuery({
    queryKey: ['trendMulti', indikator, provinsiList],
    queryFn: () => api.dashboard.trendMulti(indikator, provinsiList),
    enabled: !!indikator && provinsiList.length > 0,
    refetchOnWindowFocus: false,
  });
}

export function useComparison(indikator: string, tahun: number, semester: number) {
  return useQuery({
    queryKey: ['comparison', indikator, tahun, semester],
    queryFn: () => api.dashboard.comparison(indikator, tahun, semester),
    enabled: !!indikator && !!tahun,
    refetchOnWindowFocus: false,
  });
}

export function usePdrbSektor(provinsi: number, tahun: number) {
  return useQuery({
    queryKey: ['pdrbSektor', provinsi, tahun],
    queryFn: () => api.dashboard.pdrbSektor(provinsi, tahun),
    enabled: !!provinsi && !!tahun,
    refetchOnWindowFocus: false,
  });
}

export function useGrowthDistribution(indikator: string) {
  return useQuery({
    queryKey: ['growthDistribution', indikator],
    queryFn: () => api.dashboard.growthDistribution(indikator),
    enabled: !!indikator,
    refetchOnWindowFocus: false,
  });
}
