import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("mysql+pymysql://root:@localhost:3306/ekonomi_dwh")

# Fix staging: map id_sektor=0 -> 1 (N/A)
with engine.begin() as conn:
    conn.execute(text("UPDATE staging_ekonomi SET id_sektor = 1 WHERE id_sektor = 0 OR id_sektor IS NULL"))
    print("Staging id_sektor fixed")

# Load to fact
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE fact_ekonomi"))
    result = conn.execute(text("""
        INSERT INTO fact_ekonomi
            (id_provinsi, id_sektor, id_waktu, jenis_indikator, nilai, satuan, pertumbuhan_persen)
        SELECT
            id_provinsi,
            id_sektor,
            id_waktu,
            jenis_indikator,
            nilai,
            satuan,
            pertumbuhan_persen
        FROM staging_ekonomi
    """))
    print(f"Inserted {result.rowcount} rows into fact_ekonomi")

# Verify
count = pd.read_sql("SELECT COUNT(*) as cnt FROM fact_ekonomi", engine)
print(f"\nTotal in fact_ekonomi: {count.iloc[0,0]}")

indicator_count = pd.read_sql(
    "SELECT jenis_indikator, COUNT(*) as cnt FROM fact_ekonomi GROUP BY jenis_indikator",
    engine,
)
print("\nPer indicator:")
print(indicator_count.to_string(index=False))

sample = pd.read_sql(
    """
    SELECT dp.nama_provinsi, fe.jenis_indikator, fe.nilai, fe.satuan, dw.tahun
    FROM fact_ekonomi fe
    JOIN dim_provinsi dp ON fe.id_provinsi = dp.id_provinsi
    JOIN dim_waktu dw ON fe.id_waktu = dw.id_waktu
    LIMIT 10
    """,
    engine,
)
print("\nSample data:")
print(sample.to_string(index=False))
