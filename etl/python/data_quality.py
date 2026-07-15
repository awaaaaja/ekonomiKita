import os
import logging
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

PROCESSED_DIR = "data/processed"
TRANSFORM_FILE = f"{PROCESSED_DIR}/ekonomi_long.csv"


def check_transform_file():
    log.info("=== Data Quality: Transform File ===")
    if not os.path.exists(TRANSFORM_FILE):
        log.error(f"File tidak ditemukan: {TRANSFORM_FILE}")
        return
    df = pd.read_csv(TRANSFORM_FILE)
    total = len(df)
    log.info(f"Total rows: {total}")
    log.info(f"Columns: {list(df.columns)}")

    checks = {
        "NULL nilai": df["nilai"].isna().sum(),
        "NULL id_provinsi": df["id_provinsi"].isna().sum(),
        "NULL id_waktu": df["id_waktu"].isna().sum(),
        "Nilai negatif": (df["nilai"] < 0).sum(),
    }
    for name, val in checks.items():
        status = "PASS" if val == 0 else f"FAIL ({val})"
        log.info(f"  {name}: {status}")

    indikator_counts = df["jenis_indikator"].value_counts()
    log.info("Rows per indikator:")
    for ind, cnt in indikator_counts.items():
        log.info(f"  {ind}: {cnt}")

    min_rows = {"TPT": 250, "UMP": 250, "PDRB": 2000}
    for ind, expected in min_rows.items():
        actual = indikator_counts.get(ind, 0)
        status = "PASS" if actual >= expected else f"FAIL (got {actual}, expected >= {expected})"
        log.info(f"  {ind} row count: {status}")

    growth_null = df["pertumbuhan_persen"].isna().sum()
    log.info(f"NULL pertumbuhan_persen (year=1 tiap grup): {growth_null} (expected)")


def check_mysql(engine):
    log.info("=== Data Quality: MySQL ===")
    if engine is None:
        log.warning("No engine provided, skipping MySQL checks")
        return

    queries = [
        ("Total fact_ekonomi", "SELECT COUNT(*) as cnt FROM fact_ekonomi"),
        ("Total staging_ekonomi", "SELECT COUNT(*) as cnt FROM staging_ekonomi"),
        ("Rows per indikator", """
            SELECT jenis_indikator, COUNT(*) as cnt
            FROM fact_ekonomi GROUP BY jenis_indikator
        """),
        ("FK integrity", """
            SELECT COUNT(*) as cnt FROM fact_ekonomi fe
            LEFT JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
            WHERE dp.id_provinsi IS NULL
        """),
        ("NULL values", """
            SELECT COUNT(*) as cnt FROM fact_ekonomi
            WHERE nilai IS NULL OR id_provinsi IS NULL OR id_waktu IS NULL
        """),
        ("Negative values", """
            SELECT COUNT(*) as cnt FROM fact_ekonomi WHERE nilai < 0
        """),
        ("Sample data", "SELECT * FROM fact_ekonomi LIMIT 5"),
    ]
    with engine.connect() as conn:
        for label, query in queries:
            result = pd.read_sql(text(query), conn)
            log.info(f"{label}:")
            print(result.to_string(index=False))
            log.info("")


def main():
    check_transform_file()
    db_user = os.getenv("DB_USER", "root")
    db_pass = os.getenv("DB_PASSWORD", "")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "3306")
    db_name = os.getenv("DB_NAME", "ekonomi_dwh")
    try:
        url = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        engine = create_engine(url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        check_mysql(engine)
    except Exception as e:
        log.warning(f"MySQL tidak tersedia ({e}), skip DB checks")


if __name__ == "__main__":
    main()
