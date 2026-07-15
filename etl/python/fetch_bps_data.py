import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

# Use stadata's URL format
def fetch_dynamic(domain, var, tahun):
    url = (
        f"{BASE}/list/model/data/perpage/100000/lang/ind/"
        f"domain/{domain}/key/{API_KEY}/keyword//page/1/var/{var}/th/{tahun}"
    )
    resp = requests.get(url, timeout=30)
    if resp.status_code != 200:
        print(f"HTTP {resp.status_code}")
        return None
    data = resp.json()
    if data.get("status") != "OK":
        print(f"API Error: {data.get('message', 'unknown')}")
        return None
    return data


def parse_dynamic(data):
    dc = data.get("datacontent", {})
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    tahun_list = data.get("tahun", [])
    print(f"  vervar={len(vervar)}, turvar={len(turvar)}, tahun={len(tahun_list)}, dc={len(dc)}")
    if not dc:
        return None
    if vervar:
        print(f"  vervar sample: {[(v['val'], v['label'][:40]) for v in vervar[:5]]}")
    if turvar and turvar[0].get("val") != "0":
        print(f"  turvar sample: {[(t['val'], t['label'][:40]) for t in turvar[:5]]}")
    if tahun_list:
        print(f"  tahun sample: {[t for t in tahun_list[:5]]}")
    if dc:
        items = list(dc.items())[:5]
        print(f"  datacontent sample: {items}")
    return data


# Known domains for each province
PROV = {
    "Aceh": "1100", "Sumut": "1200", "Sumbar": "1300", "Riau": "1400",
    "Jambi": "1500", "Sumsel": "1600", "Bengkulu": "1700", "Lampung": "1800",
    "Babel": "1900", "Kepri": "2100", "DKI": "3100", "Jabar": "3200",
    "Jateng": "3300", "DIY": "3400", "Jatim": "3500", "Banten": "3600",
    "Bali": "5100", "NTB": "5200", "NTT": "5300", "Kalbar": "6100",
    "Kalteng": "6200", "Kalsel": "6300", "Kaltim": "6400", "Kaltara": "6500",
    "Sulut": "7100", "Sulteng": "7200", "Sulsel": "7300", "Sultra": "7400",
    "Gorontalo": "7500", "Sulbar": "7600", "Maluku": "8100", "Malut": "8200",
    "Papbar": "9100", "Papua": "9400", "Papsel": "9500",
}

# Search for var_id in domain for given keyword
def search_var(domain, keyword, max_pages=3):
    for page in range(1, max_pages + 1):
        url = (
            f"{BASE}/list/model/var/perpage/100/lang/ind/"
            f"domain/{domain}/key/{API_KEY}/keyword//page/{page}"
        )
        resp = requests.get(url, timeout=30)
        if resp.status_code != 200:
            break
        data = resp.json()
        if data.get("status") != "OK":
            break
        items = data.get("data", [])
        if len(items) < 2 or not isinstance(items[1], list):
            break
        for item in items[1]:
            title = str(item.get("title", "")).lower()
            if keyword in title:
                return item.get("var_id")
    return None


# === Try fetching TPT data ===
# From CSV: domain=0 has "Tingkat Pengangguran Terbuka Menurut Provinsi" var_id=...
# domain=0 means generic/national. Let's try national domain 0000
print("=== TPT: Searching in national domain (0000) ===")
var_id = search_var("0000", "penganggur")
print(f"  Found var_id={var_id}")

if var_id:
    print(f"\n  Fetching data for var_id={var_id} tahun=2023")
    data = fetch_dynamic("0000", var_id, "2023")
    if data:
        parse_dynamic(data)

# Also try per province
print("\n=== Trying TPT per province ===")
# First search in a few province domains
for prov_name, dom in [("Aceh", "1100"), ("Sumut", "1200"), ("Jabar", "3200"), ("DKI", "3100")]:
    print(f"\n  {prov_name} (domain={dom}):")
    var_id = search_var(dom, "penganggur")
    print(f"    Found var_id={var_id}")
    if var_id:
        data = fetch_dynamic(dom, var_id, "2023")
        if data:
            parse_dynamic(data)
