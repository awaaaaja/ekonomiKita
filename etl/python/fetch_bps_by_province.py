import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

def fetch(domain, var, tahun):
    url = f"{BASE}/list/model/data/domain/{domain}/var/{var}/th/{tahun}"
    resp = requests.get(url, params={"key": API_KEY}, timeout=60)
    if resp.status_code != 200:
        return None, f"HTTP {resp.status_code}"
    data = resp.json()
    if data.get("status") != "OK":
        return None, data.get("message", "unknown")
    return data, None

# Province domains
PROVINCES = [
    ("1100", "Aceh"), ("1200", "Sumatera Utara"), ("1300", "Sumatera Barat"),
    ("1400", "Riau"), ("1500", "Jambi"), ("1600", "Sumatera Selatan"),
    ("1700", "Bengkulu"), ("1800", "Lampung"), ("1900", "Kep. Bangka Belitung"),
    ("2100", "Kep. Riau"), ("3100", "DKI Jakarta"), ("3200", "Jawa Barat"),
    ("3300", "Jawa Tengah"), ("3400", "DI Yogyakarta"), ("3500", "Jawa Timur"),
    ("3600", "Banten"), ("5100", "Bali"), ("5200", "Nusa Tenggara Barat"),
    ("5300", "Nusa Tenggara Timur"), ("6100", "Kalimantan Barat"),
    ("6200", "Kalimantan Tengah"), ("6300", "Kalimantan Selatan"),
    ("6400", "Kalimantan Timur"), ("6500", "Kalimantan Utara"),
    ("7100", "Sulawesi Utara"), ("7200", "Sulawesi Tengah"),
    ("7300", "Sulawesi Selatan"), ("7400", "Sulawesi Tenggara"),
    ("7500", "Gorontalo"), ("7600", "Sulawesi Barat"),
    ("8100", "Maluku"), ("8200", "Maluku Utara"),
    ("9100", "Papua Barat"), ("9400", "Papua"),
]

# Search for var_id by keyword in each province
def find_var(domain, keyword, max_pages=5):
    for page in range(1, max_pages + 1):
        url = f"{BASE}/list/model/var/domain/{domain}"
        resp = requests.get(url, params={"key": API_KEY, "page": str(page)}, timeout=30)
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
                return item.get("var_id"), item.get("title")
    return None, None

# Try to find TPT var for a few provinces
print("=== Finding TPT vars per province ===")
tpt_vars = {}
for dom, prov in PROVINCES[:5]:
    var_id, title = find_var(dom, "penganggur")
    if var_id:
        tpt_vars[dom] = {"var_id": var_id, "title": title}
        print(f"  {prov} ({dom}): var_id={var_id} -> {str(title)[:60]}")
    else:
        print(f"  {prov} ({dom}): NOT FOUND")

# Try fetching data for provinces that have TPT var
print("\n=== Fetching TPT data ===")
all_rows = []
for dom, prov in PROVINCES[:5]:
    if dom not in tpt_vars:
        continue
    var_id = tpt_vars[dom]["var_id"]
    for th in ["2023", "2022", "2021", "2020"]:
        data, err = fetch(dom, var_id, th)
        if err:
            continue
        dc = data.get("datacontent", {})
        vervar = data.get("vervar", [])
        if not dc:
            continue
        vervar_map = {str(v["val"]): v.get("label", str(v["val"])) for v in vervar}
        for key, value in dc.items():
            # Key: vervar_val (province code) + var_id (might have extra)
            key_str = str(key)
            # For TPT, vervar likely contains province codes within this domain
            prov_label = vervar_map.get(key_str, prov)
            all_rows.append({
                "provinsi": prov_label,
                "tahun": th,
                "nilai_tpt": value,
            })
        print(f"  {prov} {th}: {len(dc)} entries")

if all_rows:
    df = pd.DataFrame(all_rows)
    print(f"\nTotal rows: {len(df)}")
    print(df.head(20).to_string())
    df.to_csv("data/raw/tpt_bps.csv", index=False)
    print("Saved to data/raw/tpt_bps.csv")
