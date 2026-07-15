from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db
from schemas import (
    DashboardSummary,
    KpiResponse,
    TrendResponse,
    TrendItem,
    MultiTrendItem,
    ComparisonResponse,
    ComparisonItem,
    SektorBreakdown,
    SektorBreakdownResponse,
    GrowthDistribution,
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_summary(db: Session = Depends(get_db)):
    total_prov = db.execute(text("SELECT COUNT(*) FROM dim_provinsi")).scalar()
    tahun_range = db.execute(
        text("SELECT CONCAT(MIN(tahun), ' - ', MAX(tahun)) FROM dim_waktu")
    ).scalar()
    indikator = (
        db.execute(
            text(
                "SELECT DISTINCT jenis_indikator FROM fact_ekonomi ORDER BY jenis_indikator"
            )
        )
        .scalars()
        .all()
    )
    total_rec = db.execute(text("SELECT COUNT(*) FROM fact_ekonomi")).scalar()
    return DashboardSummary(
        total_provinsi=total_prov,
        rentang_tahun=tahun_range,
        indikator_tersedia=list(indikator),
        total_record=total_rec,
    )


@router.get("/kpi", response_model=KpiResponse)
def get_kpi(db: Session = Depends(get_db)):
    ump = db.execute(
        text("""
            SELECT dp.nama_provinsi, fe.nilai
            FROM fact_ekonomi fe
            JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            WHERE fe.jenis_indikator = 'UMP'
            ORDER BY fe.nilai DESC
            LIMIT 1
        """)
    ).fetchone()

    tpt = db.execute(
        text("""
            SELECT fe.nilai, dw.tahun
            FROM fact_ekonomi fe
            JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
            WHERE fe.jenis_indikator = 'TPT' AND fe.id_provinsi = 11
            ORDER BY dw.tahun DESC
            LIMIT 1
        """)
    ).fetchone()

    pdrb = db.execute(
        text("""
            SELECT fe.nilai, dp.nama_provinsi, ds.nama_sektor
            FROM fact_ekonomi fe
            JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            LEFT JOIN dim_sektor ds ON fe.id_sektor = ds.id_sektor
            WHERE fe.jenis_indikator = 'PDRB' AND fe.id_sektor > 0
            ORDER BY fe.nilai DESC
            LIMIT 1
        """)
    ).fetchone()

    total_pdrb = db.execute(
        text("""
            SELECT SUM(fe.nilai)
            FROM fact_ekonomi fe
            WHERE fe.jenis_indikator = 'PDRB'
        """)
    ).scalar()

    return KpiResponse(
        ump_tertinggi=ump[0] if ump else None,
        ump_tertinggi_nilai=float(ump[1]) if ump else None,
        tpt_nasional_terbaru=float(tpt[0]) if tpt else None,
        tpt_nasional_tahun=tpt[1] if tpt else None,
        sektor_dominan=pdrb[2] if pdrb else None,
        sektor_dominan_nilai=float(pdrb[0]) if pdrb else None,
        sektor_dominan_provinsi=pdrb[1] if pdrb else None,
        total_pdrb=float(total_pdrb) if total_pdrb else None,
    )


@router.get("/trend", response_model=list[TrendResponse])
def get_trend(
    indikator: str = Query(...),
    provinsi: int = Query(...),
    sektor: int = Query(None),
    db: Session = Depends(get_db),
):
    params = {"indikator": indikator, "provinsi": provinsi}
    sektor_filter = ""
    if sektor:
        sektor_filter = " AND fe.id_sektor = :sektor"
        params["sektor"] = sektor

    rows = db.execute(
        text(
            f"""
            SELECT
                dp.nama_provinsi,
                fe.jenis_indikator,
                COALESCE(ds.nama_sektor, 'N/A') as nama_sektor,
                dw.tahun,
                dw.semester,
                dw.periode_label,
                fe.nilai,
                fe.pertumbuhan_persen
            FROM fact_ekonomi fe
            JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
            LEFT JOIN dim_sektor ds ON fe.id_sektor = ds.id_sektor
            WHERE fe.jenis_indikator = :indikator
              AND fe.id_provinsi = :provinsi
              {sektor_filter}
            ORDER BY dw.tahun, dw.semester
        """
        ),
        params,
    ).fetchall()

    if not rows:
        return []

    prov_name = rows[0][0]
    ind_name = rows[0][1]
    sek_name = rows[0][2]

    items = [
        TrendItem(
            tahun=r[3],
            semester=r[4],
            periode_label=r[5],
            nilai=float(r[6]) if r[6] else 0,
            pertumbuhan_persen=float(r[7]) if r[7] else None,
        )
        for r in rows
    ]

    return [TrendResponse(provinsi=prov_name, indikator=ind_name, sektor=sek_name, data=items)]


@router.get("/trend/multi", response_model=list[MultiTrendItem])
def get_trend_multi(
    indikator: str = Query(...),
    provinsi_list: str = Query(...),
    db: Session = Depends(get_db),
):
    prov_ids = [int(p.strip()) for p in provinsi_list.split(",") if p.strip()]
    if not prov_ids:
        return []

    placeholders = ",".join([f":p{i}" for i in range(len(prov_ids))])
    params = {"indikator": indikator}
    for i, pid in enumerate(prov_ids):
        params[f"p{i}"] = pid

    rows = db.execute(
        text(
            f"""
            SELECT
                dp.nama_provinsi,
                dw.tahun,
                dw.semester,
                dw.periode_label,
                fe.nilai,
                fe.pertumbuhan_persen
            FROM fact_ekonomi fe
            JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
            WHERE fe.jenis_indikator = :indikator
              AND fe.id_provinsi IN ({placeholders})
              AND fe.id_sektor = 1
            ORDER BY dp.nama_provinsi, dw.tahun, dw.semester
        """
        ),
        params,
    ).fetchall()

    from collections import OrderedDict

    grouped = OrderedDict()
    for r in rows:
        prov = r[0]
        if prov not in grouped:
            grouped[prov] = []
        grouped[prov].append(
            TrendItem(
                tahun=r[1],
                semester=r[2],
                periode_label=r[3],
                nilai=float(r[4]) if r[4] else 0,
                pertumbuhan_persen=float(r[5]) if r[5] else None,
            )
        )

    return [
        MultiTrendItem(provinsi=prov, data=data) for prov, data in grouped.items()
    ]


@router.get("/comparison", response_model=ComparisonResponse)
def get_comparison(
    indikator: str = Query(...),
    tahun: int = Query(...),
    semester: int = Query(1),
    db: Session = Depends(get_db),
):
    id_waktu = tahun * 10 + semester

    rows = db.execute(
        text(
            """
            SELECT
                fe.id_provinsi,
                dp.nama_provinsi,
                fe.nilai
            FROM fact_ekonomi fe
            JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            WHERE fe.jenis_indikator = :indikator
              AND fe.id_waktu = :id_waktu
            ORDER BY fe.nilai DESC
        """
        ),
        {"indikator": indikator, "id_waktu": id_waktu},
    ).fetchall()

    items = [
        ComparisonItem(id_provinsi=r[0], nama_provinsi=r[1], nilai=float(r[2]))
        for r in rows
    ]

    return ComparisonResponse(
        indikator=indikator, tahun=tahun, semester=semester, data=items
    )


@router.get("/pdrb/sektor", response_model=SektorBreakdownResponse)
def get_pdrb_sektor(
    provinsi: int = Query(...),
    tahun: int = Query(...),
    db: Session = Depends(get_db),
):
    id_waktu = tahun * 10 + 2
    params = {"provinsi": provinsi, "id_waktu": id_waktu}

    result = db.execute(
        text("""
            SELECT
                fe.id_sektor,
                ds.nama_sektor,
                ds.kategori_lapangan_usaha,
                fe.nilai
            FROM fact_ekonomi fe
            JOIN dim_sektor ds ON fe.id_sektor = ds.id_sektor
            WHERE fe.jenis_indikator = 'PDRB'
              AND fe.id_provinsi = :provinsi
              AND fe.id_waktu = :id_waktu
              AND fe.id_sektor > 0
            ORDER BY fe.nilai DESC
        """),
        params,
    )
    rows = result.fetchall()

    total = sum(float(row.nilai) for row in rows) if rows else 1

    items = [
        SektorBreakdown(
            id_sektor=row.id_sektor,
            nama_sektor=row.nama_sektor,
            kategori=row.kategori_lapangan_usaha,
            nilai=float(row.nilai),
            persentase=round(float(row.nilai) / total * 100, 2) if rows else 0,
        )
        for row in rows
    ]

    prov_name = db.execute(
        text("SELECT nama_provinsi FROM dim_provinsi WHERE id_provinsi = :id"),
        {"id": provinsi},
    ).scalar()

    return SektorBreakdownResponse(
        provinsi=prov_name or "", tahun=tahun, data=items
    )


@router.get("/growth/distribution", response_model=list[GrowthDistribution])
def get_growth_distribution(
    indikator: str = Query(...),
    db: Session = Depends(get_db),
):
    result = db.execute(
        text("""
            SELECT
                dw.tahun,
                SUM(CASE WHEN fe.pertumbuhan_persen >= 0 THEN 1 ELSE 0 END) as positif,
                SUM(CASE WHEN fe.pertumbuhan_persen < 0 THEN 1 ELSE 0 END) as negatif,
                AVG(fe.pertumbuhan_persen) as rata_rata
            FROM fact_ekonomi fe
            JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
            WHERE fe.jenis_indikator = :indikator
              AND fe.pertumbuhan_persen IS NOT NULL
              AND fe.id_sektor = 1
            GROUP BY dw.tahun
            ORDER BY dw.tahun
        """),
        {"indikator": indikator},
    )
    rows = result.fetchall()

    return [
        GrowthDistribution(
            tahun=row.tahun,
            positif=row.positif,
            negatif=row.negatif,
            rata_rata=float(row.rata_rata) if row.rata_rata else None,
        )
        for row in rows
    ]
