export interface Provinsi {
  id_provinsi: number;
  nama_provinsi: string;
  kode_bps: string;
  pulau: string;
  latitude: number;
  longitude: number;
}

export interface Sektor {
  id_sektor: number;
  nama_sektor: string;
  kategori_lapangan_usaha: string;
  kode_klu: string;
}

export interface Waktu {
  id_waktu: number;
  tahun: number;
  semester: number;
  periode_label: string;
}

export interface EkonomiData {
  id_provinsi: number;
  nama_provinsi: string;
  id_sektor: number | null;
  nama_sektor: string | null;
  id_waktu: number;
  tahun: number;
  semester: number;
  periode_label: string;
  jenis_indikator: 'TPT' | 'UMP' | 'PDRB';
  nilai: number;
  satuan: string;
  pertumbuhan_persen: number | null;
}

export interface DashboardSummary {
  total_provinsi: number;
  rentang_tahun: string;
  indikator_tersedia: string[];
  total_record: number;
}

export interface KpiResponse {
  ump_tertinggi: string | null;
  ump_tertinggi_nilai: number | null;
  tpt_nasional_terbaru: number | null;
  tpt_nasional_tahun: number | null;
  sektor_dominan: string | null;
  sektor_dominan_nilai: number | null;
  sektor_dominan_provinsi: string | null;
  total_pdrb: number | null;
}

export interface TrendItem {
  tahun: number;
  semester: number;
  periode_label: string;
  nilai: number;
  pertumbuhan_persen: number | null;
}

export interface TrendResponse {
  provinsi: string;
  indikator: string;
  sektor: string;
  data: TrendItem[];
}

export interface MultiTrendItem {
  provinsi: string;
  data: TrendItem[];
}

export interface ComparisonItem {
  id_provinsi: number;
  nama_provinsi: string;
  nilai: number;
}

export interface ComparisonResponse {
  indikator: string;
  tahun: number;
  semester: number;
  data: ComparisonItem[];
}

export interface SektorBreakdown {
  id_sektor: number;
  nama_sektor: string;
  kategori: string;
  nilai: number;
  persentase: number;
}

export interface SektorBreakdownResponse {
  provinsi: string;
  tahun: number;
  data: SektorBreakdown[];
}

export interface GrowthDistribution {
  tahun: number;
  positif: number;
  negatif: number;
  rata_rata: number | null;
}

export interface FilterState {
  indikator: string;
  provinsi: number | undefined;
  tahun: number | undefined;
  sektor: number | undefined;
  provinsiMulti: number[];
}
