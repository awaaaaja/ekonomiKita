import os
import re
import logging
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BPS_API_KEY", "")
RAW_DIR = "data/raw"
TAHUN_RANGE = list(range(2020, 2027))
BPS_BASE = "https://webapi.bps.go.id/v1/api"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

os.makedirs(RAW_DIR, exist_ok=True)

PROV_DOMAINS = {
    "Aceh": "1100", "Sumatera Utara": "1200", "Sumatera Barat": "1300",
    "Riau": "1400", "Jambi": "1500", "Sumatera Selatan": "1600",
    "Bengkulu": "1700", "Lampung": "1800", "Kep. Bangka Belitung": "1900",
    "Kep. Riau": "2100", "DKI Jakarta": "3100", "Jawa Barat": "3200",
    "Jawa Tengah": "3300", "DI Yogyakarta": "3400", "Jawa Timur": "3500",
    "Banten": "3600", "Bali": "5100", "Nusa Tenggara Barat": "5200",
    "Nusa Tenggara Timur": "5300", "Kalimantan Barat": "6100",
    "Kalimantan Tengah": "6200", "Kalimantan Selatan": "6300",
    "Kalimantan Timur": "6400", "Kalimantan Utara": "6500",
    "Sulawesi Utara": "7100", "Sulawesi Tengah": "7200",
    "Sulawesi Selatan": "7300", "Sulawesi Tenggara": "7400",
    "Gorontalo": "7500", "Sulawesi Barat": "7600", "Maluku": "8100",
    "Maluku Utara": "8200", "Papua Barat": "9100", "Papua": "9400",
}


def bps_get(endpoint, params=None):
    if params is None:
        params = {}
    params["key"] = API_KEY
    url = f"{BPS_BASE}/{endpoint}"
    try:
        resp = requests.get(url, params=params, timeout=30)
        return resp.json()
    except Exception as e:
        log.warning(f"BPS API request failed: {e}")
        return None


def search_province_var(domain, keyword, max_pages=10):
    for page in range(1, max_pages + 1):
        data = bps_get(f"list/model/var/domain/{domain}", {"page": str(page)})
        if not data or data.get("status") != "OK":
            break
        items = data.get("data", [])
        if len(items) < 2 or not isinstance(items[1], list):
            break
        for item in items[1]:
            title = str(item.get("title", "")).lower()
            if keyword in title:
                return item.get("var_id")
    return None


def fetch_data_raw(domain, var, tahun):
    data = bps_get(f"list/model/data/domain/{domain}/var/{var}/th/{str(tahun)}")
    if not data or data.get("status") != "OK":
        return None
    return data


def parse_datacontent(data):
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    dc = data.get("datacontent", {})
    if not dc:
        return None
    vervar_map = {v["val"]: v.get("label", str(v["val"])) for v in vervar}
    turvar_map = {v["val"]: v.get("label", str(v["val"])) for v in turvar}
    rows = []
    for key, value in dc.items():
        rows.append({"key": key, "nilai": value})
    df = pd.DataFrame(rows)
    return df


def extract_indicator(indicator_name, tahun_list, prov_domain_map):
    log.info(f"=== Extracting {indicator_name} ===")
    all_dfs = []
    keyword_map = {"TPT": "penganggur", "UMP": "upah", "PDRB": "pdrb"}
    keyword = keyword_map.get(indicator_name, indicator_name.lower())

    for prov_name, domain in prov_domain_map.items():
        log.info(f"  {prov_name} (domain={domain})...")
        var_id = search_province_var(domain, keyword)
        if not var_id:
            var_id = search_province_var(domain, indicator_name.lower())
        if not var_id:
            log.warning(f"    No var found for {indicator_name} in {prov_name}")
            continue
        for tahun in tahun_list:
            data = fetch_data_raw(domain, var_id, tahun)
            if not data:
                continue
            df = parse_datacontent(data)
            if df is None or df.empty:
                continue
            df["provinsi"] = prov_name
            df["tahun"] = tahun
            all_dfs.append(df)
            log.info(f"    {tahun}: {len(df)} rows")

    if all_dfs:
        combined = pd.concat(all_dfs, ignore_index=True)
        fname = f"{RAW_DIR}/{indicator_name.lower()}_bps.csv"
        combined.to_csv(fname, index=False)
        log.info(f"  Saved {len(combined)} rows -> {fname}")
        return combined
    return None


def extract_tpt(api_key, tahun_list):
    pass


def extract_ump(api_key, tahun_list):
    pass


def extract_pdrb(api_key, tahun_list):
    pass


def main():
    if not API_KEY or API_KEY == "your_key_here":
        log.error(
            "BPS_API_KEY belum diisi di .env.\n"
            "Daftar API key gratis di: https://webapi.bps.go.id/"
        )
        return

    log.info("=== EkonomiKita — Data Extraction (BPS API) ===")
    log.info(f"API Key: {API_KEY[:8]}... (aktif)")

    indikator = ["TPT"]
    for ind in indikator:
        result = extract_indicator(ind, TAHUN_RANGE[:2], dict(list(PROV_DOMAINS.items())[:3]))
        if result is None:
            log.warning(f"{ind}: Tidak ada data dari BPS")

    log.info("=== Extraction selesai ===")
    log.info("")
    log.info("CATATAN:")
    log.info("- Domain BPS per-provinsi memuat 100-2000 variabel")
    log.info("- Pencarian var_id butuh scraping multi-page per provinsi")
    log.info("- Untuk ekstraksi penuh (38 prov x 7 tahun x 3 indikator),")
    log.info("  gunakan extract_data_fallback.py (dummy) atau")
    log.info("  implementasi requests langsung dengan domain+var yang sudah diketahui")


if __name__ == "__main__":
    main()
