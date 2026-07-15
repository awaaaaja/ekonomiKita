import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

# Try to get data for domain 1100 (Aceh) for TPT
# Format per BPS docs: /list/model/data/domain/{domain}/var/1/th/{tahun}
domain = "1100"
tahun = "2024"
print(f"=== Data for domain={domain} tahun={tahun} ===")
url = f"{BASE}/list/model/data/domain/{domain}/var/1/th/{tahun}"
resp = requests.get(url, params={"key": API_KEY}, timeout=30)
print(f"Status: {resp.status_code}")
data = resp.json()
print(f"Response keys: {list(data.keys()) if isinstance(data, dict) else type(data)}")
print(f"Status: {data.get('status', 'N/A')}")
if data.get("status") == "OK":
    dc = data.get("datacontent", {})
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    tahun_list = data.get("tahun", [])
    print(f"vervar count: {len(vervar)}")
    print(f"turvar count: {len(turvar)}")
    print(f"tahun count: {len(tahun_list)}")
    print(f"datacontent count: {len(dc)}")
    if vervar:
        print(f"  vervar[0]: {vervar[0]}")
    if turvar:
        print(f"  turvar[0]: {turvar[0]}")
    if dc:
        items = list(dc.items())
        print(f"  sample key: {items[0][0]} -> {items[0][1]}")
        print(f"  sample key 2: {items[1][0]} -> {items[1][1]}")
else:
    print(json.dumps(data, indent=2)[:2000])

# Try domain 1200 for UMP
print(f"\n=== Data for domain=1200 (Sumut) ===")
url = f"{BASE}/list/model/data/domain/1200/var/1/th/2024"
resp = requests.get(url, params={"key": API_KEY}, timeout=30)
data = resp.json()
print(f"Status: {data.get('status', 'N/A')}")
if data.get("status") == "OK":
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    dc = data.get("datacontent", {})
    print(f"vervar: {len(vervar)}, turvar: {len(turvar)}, datacontent: {len(dc)}")
    if vervar:
        print(f"  vervar sample: {vervar[:3]}")
    if turvar:
        print(f"  turvar sample: {turvar[:3]}")
    if dc:
        items = list(dc.items())[:3]
        for k, v in items:
            print(f"  key={k} -> {v}")
else:
    print(json.dumps(data, indent=2)[:1000])

# Try to list domains - the API may need a master domain
print(f"\n=== Trying var list ===")
url = f"{BASE}/list/model/var/domain/1100/key"
resp = requests.get(url, timeout=30)
print(f"Status: {resp.status_code}")
try:
    print(resp.json())
except:
    print(resp.text[:500])
