from pydantic import BaseModel
from typing import Optional


class ProvinsiBase(BaseModel):
    id_provinsi: int
    nama_provinsi: str
    kode_bps: Optional[str] = None
    pulau: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    class Config:
        from_attributes = True


class SektorBase(BaseModel):
    id_sektor: int
    nama_sektor: str
    kategori_lapangan_usaha: Optional[str] = None
    kode_klu: Optional[str] = None

    class Config:
        from_attributes = True


class WaktuBase(BaseModel):
    id_waktu: int
    tahun: int
    semester: Optional[int] = None
    periode_label: Optional[str] = None

    class Config:
        from_attributes = True


class EkonomiResponse(BaseModel):
    id_provinsi: int
    nama_provinsi: str
    id_sektor: Optional[int] = None
    nama_sektor: Optional[str] = None
    id_waktu: int
    tahun: int
    semester: Optional[int] = None
    periode_label: Optional[str] = None
    jenis_indikator: str
    nilai: float
    satuan: Optional[str] = None
    pertumbuhan_persen: Optional[float] = None


class DashboardSummary(BaseModel):
    total_provinsi: int
    rentang_tahun: str
    indikator_tersedia: list[str]
    total_record: int


class KpiResponse(BaseModel):
    ump_tertinggi: Optional[str] = None
    ump_tertinggi_nilai: Optional[float] = None
    tpt_nasional_terbaru: Optional[float] = None
    tpt_nasional_tahun: Optional[int] = None
    sektor_dominan: Optional[str] = None
    sektor_dominan_nilai: Optional[float] = None
    sektor_dominan_provinsi: Optional[str] = None
    total_pdrb: Optional[float] = None


class TrendItem(BaseModel):
    tahun: int
    semester: int
    periode_label: str
    nilai: float
    pertumbuhan_persen: Optional[float] = None


class TrendResponse(BaseModel):
    provinsi: str
    indikator: str
    sektor: Optional[str] = None
    data: list[TrendItem]


class MultiTrendItem(BaseModel):
    provinsi: str
    data: list[TrendItem]


class ComparisonItem(BaseModel):
    id_provinsi: int
    nama_provinsi: str
    nilai: float


class ComparisonResponse(BaseModel):
    indikator: str
    tahun: int
    semester: int
    data: list[ComparisonItem]


class SektorBreakdown(BaseModel):
    id_sektor: int
    nama_sektor: str
    kategori: Optional[str] = None
    nilai: float
    persentase: float


class SektorBreakdownResponse(BaseModel):
    provinsi: str
    tahun: int
    data: list[SektorBreakdown]


class GrowthDistribution(BaseModel):
    tahun: int
    positif: int
    negatif: int
    rata_rata: Optional[float] = None
