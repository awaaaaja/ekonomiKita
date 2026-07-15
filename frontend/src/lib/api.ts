const BASE = '/api';

async function fetchJSON<T>(url: string): Promise<T> {
  const res = await fetch(`${BASE}${url}`);
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
  return res.json();
}

export const api = {
  provinsi: {
    list: () => fetchJSON<import('../types').Provinsi[]>('/provinsi'),
    get: (id: number) => fetchJSON<import('../types').Provinsi>(`/provinsi/${id}`),
  },
  sektor: {
    list: () => fetchJSON<import('../types').Sektor[]>('/sektor'),
  },
  waktu: {
    list: () => fetchJSON<import('../types').Waktu[]>('/waktu'),
  },
  indikator: {
    tpt: (params?: { provinsi?: number; tahun?: number }) => {
      const q = new URLSearchParams();
      if (params?.provinsi) q.set('provinsi', String(params.provinsi));
      if (params?.tahun) q.set('tahun', String(params.tahun));
      return fetchJSON<import('../types').EkonomiData[]>(`/indikator/tpt?${q}`);
    },
    ump: (params?: { provinsi?: number; tahun?: number }) => {
      const q = new URLSearchParams();
      if (params?.provinsi) q.set('provinsi', String(params.provinsi));
      if (params?.tahun) q.set('tahun', String(params.tahun));
      return fetchJSON<import('../types').EkonomiData[]>(`/indikator/ump?${q}`);
    },
    pdrb: (params?: { provinsi?: number; sektor?: number; tahun?: number }) => {
      const q = new URLSearchParams();
      if (params?.provinsi) q.set('provinsi', String(params.provinsi));
      if (params?.sektor) q.set('sektor', String(params.sektor));
      if (params?.tahun) q.set('tahun', String(params.tahun));
      return fetchJSON<import('../types').EkonomiData[]>(`/indikator/pdrb?${q}`);
    },
  },
  dashboard: {
    summary: () => fetchJSON<import('../types').DashboardSummary>('/dashboard/summary'),
    kpi: () => fetchJSON<import('../types').KpiResponse>('/dashboard/kpi'),
    trend: (indikator: string, provinsi: number, sektor?: number) => {
      const q = new URLSearchParams({ indikator, provinsi: String(provinsi) });
      if (sektor !== undefined) q.set('sektor', String(sektor));
      return fetchJSON<import('../types').TrendResponse[]>(`/dashboard/trend?${q}`);
    },
    trendMulti: (indikator: string, provinsiList: number[]) => {
      const q = new URLSearchParams({ indikator, provinsi_list: provinsiList.join(',') });
      return fetchJSON<import('../types').MultiTrendItem[]>(`/dashboard/trend/multi?${q}`);
    },
    comparison: (indikator: string, tahun: number, semester: number) => {
      const q = new URLSearchParams({ indikator, tahun: String(tahun), semester: String(semester) });
      return fetchJSON<import('../types').ComparisonResponse>(`/dashboard/comparison?${q}`);
    },
    pdrbSektor: (provinsi: number, tahun: number) => {
      const q = new URLSearchParams({ provinsi: String(provinsi), tahun: String(tahun) });
      return fetchJSON<import('../types').SektorBreakdownResponse>(`/dashboard/pdrb/sektor?${q}`);
    },
    growthDistribution: (indikator: string) => {
      const q = new URLSearchParams({ indikator });
      return fetchJSON<import('../types').GrowthDistribution[]>(`/dashboard/growth/distribution?${q}`);
    },
  },
};
