import os
import json
import time
import logging
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BPS_API_KEY", "")
RAW_DIR = "data/raw"
TAHUN_RANGE = list(range(2020, 2027))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

os.makedirs(RAW_DIR, exist_ok=True)

BPS_API_BASE = "https://webapi.bps.go.id/v1/api"


def fetch_bps_table(domain, tahun, keyword_label=None):
    """
    Fetch data dari WebAPI BPS untuk domain tertentu.
    Endpoint: {BPS_API_BASE}/list/model/data/domain/{domain}/var/1/th/{tahun}
    Dokumentasi: https://webapi.bps.go.id/docs
    """
    url = f"{BPS_API_BASE}/list/model/data/domain/{domain}/var/1/th/{tahun}"
    params = {"key": API_KEY}

    log.info(f"Fetching domain={domain}, tahun={tahun}")
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status") != "OK":
        log.warning(f"  API status not OK for domain={domain} tahun={tahun}")
        return None

    datacontent = data.get("datacontent", {})
    vervar = data.get("vervar", [])      # variabel (provinsi)
    turvar = data.get("turvar", [])      # turunan variabel (sektor/indikator)
    tahun_list = data.get("tahun", [])   # periode

    if not datacontent:
        log.warning(f"  Empty datacontent for domain={domain}")
        return None

    # Build lookup maps
    vervar_map = {v["val"]: v["label"] for v in vervar}
    turvar_map = {v["val"]: v["label"] for v in turvar}
    tahun_map = {t["val"]: t["label"] for t in tahun_list}

    # Parse datacontent: key format = {id_var}{var_id}{id_turvar}{tahun_val}
    # Asumsi var=1 (default)
    rows = []
    for key, value in datacontent.items():
        # Key format: id_var + var + id_turvar + tahun_val
        # Panjang bervariasi tergantung BPS, coba parse heuristic
        if len(key) < 4:
            continue
        # Heuristic: var_id is known (1), split berdasarkan posisi
        var_id = "1"
        # Setelah var_id, sisanya: id_var + id_turvar + tahun_val
        # Tergantung format aktual — fallback: treat the key structure as-is
        # Untuk minimal, simpan key dan value mentah
        rows.append({"key": key, "nilai": value})

    df = pd.DataFrame(rows)
    return df


def fetch_tpt_fallback(tahun_list):
    """Fallback: unduh CSV manual atau gunakan data dummy untuk testing pipeline."""
    log.warning("Fallback: tidak ada endpoint BPS yang cocok — gunakan data dummy")
    data = []
    for tahun in tahun_list:
        for prov in range(1, 39):
            data.append({
                "provinsi": f"Provinsi_{prov:02d}",
                "tahun": tahun,
                "nilai_tpt": round(3.0 + (prov * 0.2), 2),
            })
    df = pd.DataFrame(data)
    df.to_csv(f"{RAW_DIR}/tpt_dummy.csv", index=False)
    log.info(f"  Generated dummy TPT: {len(df)} rows")
    return df


def fetch_ump_fallback(tahun_list):
    """Fallback dummy UMP."""
    data = []
    for tahun in tahun_list:
        for prov in range(1, 39):
            data.append({
                "provinsi": f"Provinsi_{prov:02d}",
                "tahun": tahun,
                "nilai_ump": round(2000000 + (prov * 50000) + (tahun - 2020) * 100000, 0),
            })
    df = pd.DataFrame(data)
    df.to_csv(f"{RAW_DIR}/ump_dummy.csv", index=False)
    log.info(f"  Generated dummy UMP: {len(df)} rows")
    return df


def fetch_pdrb_fallback(tahun_list):
    """Fallback dummy PDRB per sektor."""
    sektor_list = [
        "Pertanian", "Pertambangan", "Industri", "Konstruksi",
        "Perdagangan", "Transportasi", "Jasa Keuangan", "Jasa Lainnya"
    ]
    data = []
    for tahun in tahun_list:
        for prov in range(1, 39):
            for sektor in sektor_list:
                data.append({
                    "provinsi": f"Provinsi_{prov:02d}",
                    "sektor": sektor,
                    "tahun": tahun,
                    "nilai_pdrb": round(5000 + (prov * 200) + (sektor_list.index(sektor) * 100), 2),
                })
    df = pd.DataFrame(data)
    df.to_csv(f"{RAW_DIR}/pdrb_dummy.csv", index=False)
    log.info(f"  Generated dummy PDRB: {len(df)} rows")
    return df


def main():
    if not API_KEY or API_KEY == "your_key_here":
        log.warning("BPS_API_KEY belum diisi — gunakan mode dummy untuk testing pipeline")
        log.info("=== Generate data dummy ===")
        fetch_tpt_fallback(TAHUN_RANGE)
        fetch_ump_fallback(TAHUN_RANGE)
        fetch_pdrb_fallback(TAHUN_RANGE)
        log.info("=== Dummy data selesai — ganti dengan data BPS asli ===")
        return

    log.info("=== EkonomiKita — Data Extraction (Fallback) ===")

    # Contoh jika ingin menggunakan API langsung:
    # df = fetch_bps_table(domain="1900", tahun=2025)
    # if df is not None:
    #     df.to_csv(f"{RAW_DIR}/bps_raw.csv", index=False)

    log.info("Fallback: belum ada implementasi spesifik untuk tabel BPS")
    log.info("Gunakan extract_data.py (stadata) sebagai primary method")


if __name__ == "__main__":
    main()
