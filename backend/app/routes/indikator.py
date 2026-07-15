from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db
from schemas import EkonomiResponse

router = APIRouter(prefix="/api/indikator", tags=["Indikator"])

BASE_QUERY = """
    SELECT
        fe.id_provinsi,
        dp.nama_provinsi,
        fe.id_sektor,
        ds.nama_sektor,
        fe.id_waktu,
        dw.tahun,
        dw.semester,
        dw.periode_label,
        fe.jenis_indikator,
        fe.nilai,
        fe.satuan,
        fe.pertumbuhan_persen
    FROM fact_ekonomi fe
    JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
    JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
    LEFT JOIN dim_sektor ds ON fe.id_sektor = ds.id_sektor
    WHERE fe.jenis_indikator = :indikator
"""


@router.get("/tpt", response_model=list[EkonomiResponse])
def get_tpt(
    provinsi: int = Query(None),
    tahun: int = Query(None),
    db: Session = Depends(get_db),
):
    q = BASE_QUERY
    params = {"indikator": "TPT"}
    if provinsi:
        q += " AND fe.id_provinsi = :provinsi"
        params["provinsi"] = provinsi
    if tahun:
        q += " AND dw.tahun = :tahun"
        params["tahun"] = tahun
    q += " ORDER BY dw.tahun, dw.semester, fe.id_provinsi"
    result = db.execute(text(q), params)
    return result.fetchall()


@router.get("/ump", response_model=list[EkonomiResponse])
def get_ump(
    provinsi: int = Query(None),
    tahun: int = Query(None),
    db: Session = Depends(get_db),
):
    q = BASE_QUERY
    params = {"indikator": "UMP"}
    if provinsi:
        q += " AND fe.id_provinsi = :provinsi"
        params["provinsi"] = provinsi
    if tahun:
        q += " AND dw.tahun = :tahun"
        params["tahun"] = tahun
    q += " ORDER BY dw.tahun, dw.semester, fe.id_provinsi"
    result = db.execute(text(q), params)
    return result.fetchall()


@router.get("/pdrb", response_model=list[EkonomiResponse])
def get_pdrb(
    provinsi: int = Query(None),
    sektor: int = Query(None),
    tahun: int = Query(None),
    db: Session = Depends(get_db),
):
    q = BASE_QUERY
    params = {"indikator": "PDRB"}
    if provinsi:
        q += " AND fe.id_provinsi = :provinsi"
        params["provinsi"] = provinsi
    if sektor:
        q += " AND fe.id_sektor = :sektor"
        params["sektor"] = sektor
    if tahun:
        q += " AND dw.tahun = :tahun"
        params["tahun"] = tahun
    q += " ORDER BY dw.tahun, dw.semester, fe.id_provinsi, fe.id_sektor"
    result = db.execute(text(q), params)
    return result.fetchall()
