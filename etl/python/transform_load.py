import os
import re
import logging
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
TAHUN_RANGE = list(range(2020, 2027))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

os.makedirs(PROCESSED_DIR, exist_ok=True)

DIM_PROVINSI = [
    "Aceh", "Sumatera Utara", "Sumatera Barat", "Riau", "Jambi",
    "Sumatera Selatan", "Bengkulu", "Lampung", "Kep. Bangka Belitung", "Kep. Riau",
    "DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur",
    "Banten", "Bali", "Nusa Tenggara Barat", "Nusa Tenggara Timur",
    "Kalimantan Barat", "Kalimantan Tengah", "Kalimantan Selatan", "Kalimantan Timur",
    "Kalimantan Utara", "Sulawesi Utara", "Sulawesi Tengah", "Sulawesi Selatan",
    "Sulawesi Tenggara", "Gorontalo", "Sulawesi Barat",
    "Maluku", "Maluku Utara",
    "Papua Barat", "Papua", "Papua Selatan", "Papua Tengah", "Papua Pegunungan",
    "Papua Barat Daya",
]

DIM_SEKTOR_CSV = [
    "Pertanian, Kehutanan, dan Perikanan",
    "Pertambangan dan Penggalian",
    "Industri Pengolahan",
    "Pengadaan Listrik dan Gas",
    "Pengadaan Air, Pengelolaan Sampah, dan Daur Ulang",
    "Konstruksi",
    "Perdagangan Besar dan Eceran",
    "Transportasi dan Pergudangan",
    "Penyediaan Akomodasi dan Makan Minum",
    "Informasi dan Komunikasi",
    "Jasa Keuangan dan Asuransi",
    "Real Estat",
    "Jasa Perusahaan",
    "Administrasi Pemerintahan",
    "Jasa Pendidikan",
    "Jasa Kesehatan dan Kegiatan Sosial",
    "Jasa Lainnya",
]

DIM_SEKTOR_FALLBACK = [
    "Pertanian", "Pertambangan", "Industri", "Konstruksi",
    "Perdagangan", "Transportasi", "Jasa Keuangan", "Jasa Lainnya",
]

SEKTOR_MAP = {
    "Pertanian": "Pertanian, Kehutanan, dan Perikanan",
    "Pertambangan": "Pertambangan dan Penggalian",
    "Industri": "Industri Pengolahan",
    "Konstruksi": "Konstruksi",
    "Perdagangan": "Perdagangan Besar dan Eceran",
    "Transportasi": "Transportasi dan Pergudangan",
    "Jasa Keuangan": "Jasa Keuangan dan Asuransi",
    "Jasa Lainnya": "Jasa Lainnya",
}

PROV_MAP_NUM = {
    f"Provinsi_{i+1:02d}": name for i, name in enumerate(DIM_PROVINSI)
}


def _extract_prov_number(prov_str):
    m = re.search(r'(\d+)', str(prov_str))
    if m:
        idx = int(m.group(1)) - 1
        if 0 <= idx < len(DIM_PROVINSI):
            return DIM_PROVINSI[idx]
    return prov_str


def _id_waktu(tahun):
    return int(tahun) * 10 + 2


def _load_dim_provinsi_dict():
    return {name: i + 1 for i, name in enumerate(DIM_PROVINSI)}


def _load_dim_sektor_dict():
    result = {}
    for i, name in enumerate(DIM_SEKTOR_CSV):
        result[name] = i + 1
    result["N/A"] = 0
    return result


def _load_dim_waktu_dict():
    return {_id_waktu(t): t for t in TAHUN_RANGE}


def load_dim_tables_from_mysql(engine):
    try:
        dim_prov = pd.read_sql("SELECT id_provinsi, nama_provinsi FROM dim_provinsi", engine)
        dim_sektor = pd.read_sql("SELECT id_sektor, nama_sektor FROM dim_sektor", engine)
        dim_waktu = pd.read_sql("SELECT id_waktu, tahun FROM dim_waktu", engine)
        log.info("Dimension tables loaded from MySQL")
        return dim_prov, dim_sektor, dim_waktu
    except Exception as e:
        log.warning(f"Cannot load from MySQL ({e}), using embedded dimension data")
        return None, None, None


def standardize_provinsi(df, kolom_provinsi="provinsi"):
    prov_map = _load_dim_provinsi_dict()
    def _map(p):
        p = str(p).strip()
        if p in prov_map:
            return p, prov_map[p]
        mapped = PROV_MAP_NUM.get(p, _extract_prov_number(p))
        if mapped in prov_map:
            return mapped, prov_map[mapped]
        return p, None
    result = df[kolom_provinsi].apply(_map)
    df["nama_provinsi"] = result.apply(lambda x: x[0])
    df["id_provinsi"] = result.apply(lambda x: x[1]).astype("Int64")
    unmapped = df["id_provinsi"].isna().sum()
    if unmapped:
        log.warning(f"{unmapped} rows with unmapped province names")
    return df


def reshape_tpt(df):
    log.info("Reshaping TPT data...")
    required = {"provinsi", "tahun", "nilai_tpt"}
    if required.issubset(df.columns):
        df = df.rename(columns={"nilai_tpt": "nilai"})
        df["jenis_indikator"] = "TPT"
        df["satuan"] = "Persen"
        df["id_sektor"] = 0
    else:
        log.warning("TPT columns mismatch, attempting auto-detect")
        df = df.rename(columns={c: "nilai" for c in df.columns if c not in ("provinsi", "tahun")})
        df["jenis_indikator"] = "TPT"
        df["satuan"] = "Persen"
        df["id_sektor"] = 0
    return df


def reshape_ump(df):
    log.info("Reshaping UMP data...")
    required = {"provinsi", "tahun", "nilai_ump"}
    if required.issubset(df.columns):
        df = df.rename(columns={"nilai_ump": "nilai"})
        df["jenis_indikator"] = "UMP"
        df["satuan"] = "Rupiah"
        df["id_sektor"] = 0
    else:
        df = df.rename(columns={c: "nilai" for c in df.columns if c not in ("provinsi", "tahun")})
        df["jenis_indikator"] = "UMP"
        df["satuan"] = "Rupiah"
        df["id_sektor"] = 0
    return df


def reshape_pdrb(df):
    log.info("Reshaping PDRB data...")
    required = {"provinsi", "sektor", "tahun", "nilai_pdrb"}
    if required.issubset(df.columns):
        df = df.rename(columns={"nilai_pdrb": "nilai"})
    else:
        df = df.rename(columns={c: "nilai" for c in df.columns if c not in ("provinsi", "sektor", "tahun")})
    df["jenis_indikator"] = "PDRB"
    df["satuan"] = "Miliar Rupiah"
    df["sektor"] = df["sektor"].map(SEKTOR_MAP).fillna(df["sektor"])
    sektor_map = _load_dim_sektor_dict()
    df["id_sektor"] = df["sektor"].map(sektor_map).fillna(0).astype("Int64")
    return df


def calculate_growth(df):
    log.info("Calculating growth percentages...")
    group_cols = ["id_provinsi"]
    if "id_sektor" in df.columns:
        group_cols.append("id_sektor")
    df = df.sort_values(["id_provinsi", "id_waktu"])
    df["pertumbuhan_persen"] = (
        df.groupby(group_cols)["nilai"].pct_change() * 100
    ).round(2)
    return df


def data_quality_check(df):
    log.info("Running data quality checks...")
    total = len(df)
    errors = {}
    null_nilai = df["nilai"].isna().sum()
    if null_nilai:
        errors["null_nilai"] = null_nilai
    negative_nilai = (df["nilai"] < 0).sum()
    if negative_nilai:
        errors["negative_nilai"] = negative_nilai
    null_prov = df["id_provinsi"].isna().sum()
    if null_prov:
        errors["null_id_provinsi"] = null_prov
    null_waktu = df["id_waktu"].isna().sum()
    if null_waktu:
        errors["null_id_waktu"] = null_waktu
    rows_failed = sum(errors.values()) if errors else 0
    rows_passed = total - rows_failed
    result = {
        "total_rows": total,
        "rows_passed": rows_passed,
        "rows_failed": rows_failed,
        "errors": errors,
    }
    if errors:
        for k, v in errors.items():
            log.warning(f"  {k}: {v} rows")
    else:
        log.info("  All checks passed")
    return result


def read_raw_csv(pattern=None):
    if pattern:
        import glob
        files = glob.glob(pattern)
    else:
        files = [os.path.join(RAW_DIR, f) for f in os.listdir(RAW_DIR) if f.endswith(".csv")]
    return [f for f in files if os.path.isfile(f)]


def read_indicator_csv(indicator):
    pattern = f"{RAW_DIR}/{indicator}*.csv"
    files = read_raw_csv(pattern)
    if not files:
        log.warning(f"No CSV files found for {indicator}")
        return None
    dfs = []
    for f in sorted(files):
        log.info(f"Reading {f}")
        df = pd.read_csv(f)
        dfs.append(df)
    return pd.concat(dfs, ignore_index=True)


def transform_all():
    log.info("=== EkonomiKita — Transform & Load ===")
    all_dfs = []

    for indicator in ["tpt", "ump", "pdrb"]:
        df = read_indicator_csv(indicator)
        if df is None or df.empty:
            log.warning(f"Skipping {indicator}: no data")
            continue
        if indicator == "tpt":
            df = reshape_tpt(df)
        elif indicator == "ump":
            df = reshape_ump(df)
        elif indicator == "pdrb":
            df = reshape_pdrb(df)
        df = standardize_provinsi(df)
        df["id_waktu"] = df["tahun"].apply(_id_waktu).astype("Int64")
        df["nilai"] = pd.to_numeric(df["nilai"], errors="coerce")
        df.dropna(subset=["nilai"], inplace=True)
        all_dfs.append(df)
        log.info(f"  {indicator.upper()}: {len(df)} rows after reshape")

    if not all_dfs:
        log.error("No data to transform. Run extract_data_fallback.py first.")
        return None

    combined = pd.concat(all_dfs, ignore_index=True)
    combined = calculate_growth(combined)
    qc = data_quality_check(combined)
    combined["pertumbuhan_persen"] = combined["pertumbuhan_persen"].round(2)

    cols = ["id_provinsi", "id_sektor", "id_waktu", "jenis_indikator", "nilai", "satuan", "pertumbuhan_persen"]
    final = combined[cols].copy()
    final = final.sort_values(["jenis_indikator", "id_provinsi", "id_waktu"]).reset_index(drop=True)

    out_path = f"{PROCESSED_DIR}/ekonomi_long.csv"
    final.to_csv(out_path, index=False)
    log.info(f"Transformed data saved to {out_path} ({len(final)} rows)")
    log.info(f"Quality: {qc['rows_passed']}/{qc['total_rows']} rows passed")

    return final, qc


def load_to_mysql(df, engine):
    if engine is None:
        log.error("No database engine provided")
        return False
    try:
        log.info("Loading to staging_ekonomi...")
        df.to_sql(
            "staging_ekonomi",
            engine,
            if_exists="replace",
            index=False,
            chunksize=100,
            method="multi",
        )
        log.info("Loading to fact_ekonomi...")
        with engine.begin() as conn:
            conn.execute("TRUNCATE TABLE fact_ekonomi")
            conn.execute("""
                INSERT INTO fact_ekonomi
                (id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen)
                SELECT id_provinsi, IFNULL(id_sektor, 0), id_waktu, jenis_indikator,
                       nilai, satuan, pertumbuhan_persen
                FROM staging_ekonomi
            """)
        log.info("Load to MySQL selesai")
        return True
    except Exception as e:
        log.error(f"Load to MySQL gagal: {e}")
        return False


def main():
    final = transform_all()
    if final is None:
        log.info("Gunakan extract_data_fallback.py dulu untuk generate dummy data")
        log.info("  .\\venv\\Scripts\\python etl\\python\\extract_data_fallback.py")
        return

    if len(final) == 2:
        df, qc = final
        log.info(f"Transform selesai. QC: {qc}")
        log.info(f"Output: data/processed/ekonomi_long.csv")
        log.info(f"Total baris: {len(df)}")
        log.info(f"Contoh data:")
        print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
