import os
import time
import logging
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BPS_API_KEY", "")
RAW_DIR = "data/raw"
BASE = "https://webapi.bps.go.id/v1/api"
TAHUN_LIST = ["2020", "2021", "2022", "2023"]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)
os.makedirs(RAW_DIR, exist_ok=True)

# Province domain mapping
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

# Known var_ids from the BPS CSV catalog
# Domain=0 (national master catalog)
INDICATOR_VARS = {
    "TPT": {"domain": "0", "var": "543", "desc": "Tingkat Pengangguran Terbuka Menurut Provinsi"},
    "UMP": {"domain": "0", "var": "220", "desc": "Upah Minimum Regional/Propinsi"},
    "PDRB": {"domain": "0", "var": "75", "desc": "Produk Domestik Regional Bruto"},
}

def fetch_with_retry(domain, var, tahun, max_retries=3):
    url = f"{BASE}/list/model/data/domain/{domain}/var/{var}/th/{tahun}"
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params={"key": API_KEY}, timeout=30)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") == "OK" and data.get("datacontent"):
                    return data
                elif data.get("status") == "OK":
                    log.warning(f"  No datacontent for domain={domain} var={var} th={tahun}")
                    return None
            log.warning(f"  Attempt {attempt+1}: HTTP {resp.status_code}")
        except Exception as e:
            log.warning(f"  Attempt {attempt+1}: {e}")
        time.sleep(2)
    return None

def extract_tpt():
    log.info("=== Extracting TPT via direct BPS API ===")
    # Try national domain with known var_id
    data = fetch_with_retry("0", "543", "2023")
    if data:
        log.info("  Found TPT data via domain=0 var=543!")
    else:
        log.warning("  Domain=0 approach failed. Trying per-province...")
    return None

def main():
    if not API_KEY or API_KEY == "your_key_here":
        log.error("BPS_API_KEY not configured")
        return

    log.info("=== EkonomiKita — BPS Data Extraction ===")
    log.info("Testing known domain+var combinations...")

    for name, spec in INDICATOR_VARS.items():
        log.info(f"\n{name}: domain={spec['domain']}, var={spec['var']} ({spec['desc']})")
        for th in TAHUN_LIST[:2]:
            data = fetch_with_retry(spec["domain"], spec["var"], th)
            if data:
                dc = data.get("datacontent", {})
                vervar = data.get("vervar", [])
                turvar = data.get("turvar", [])
                log.info(f"  {th}: dc={len(dc)}, vervar={len(vervar)}, turvar={len(turvar)}")
                if dc:
                    log.info(f"  SAMPLE: {list(dc.items())[:3]}")
            else:
                log.info(f"  {th}: No data")

    log.info("\n=== Trying per-province TPT ===")
    # Try known province+var combinations
    prov_tests = [("1100", "Aceh", "97"), ("1200", "Sumut", "43"),
                  ("1300", "Sumbar", "129"), ("1400", "Riau", "42")]
    for dom, prov, var_id in prov_tests:
        log.info(f"\n  {prov} (domain={dom}, var={var_id}):")
        for th in TAHUN_LIST[:2]:
            data = fetch_with_retry(dom, var_id, th)
            if data:
                dc = data.get("datacontent", {})
                vervar = data.get("vervar", [])
                if dc:
                    vervar_map = {str(v["val"]): v.get("label","") for v in vervar}
                    rows = []
                    for key, val in dc.items():
                        label = vervar_map.get(str(key), key)
                        rows.append({"provinsi": prov, "kategori": label, "nilai": val, "tahun": th})
                    df = pd.DataFrame(rows)
                    log.info(f"    {th}: {len(df)} rows, sample: {rows[:2]}")
                else:
                    log.info(f"    {th}: no datacontent")
            else:
                log.info(f"    {th}: failed/timeout")

if __name__ == "__main__":
    main()
