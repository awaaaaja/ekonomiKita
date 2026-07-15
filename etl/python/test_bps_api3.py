import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

# Test different years for domain=1100 (Aceh PDRB by sector)
for th in ["2020", "2021", "2022", "2023"]:
    print(f"\n=== Domain=1100 (Aceh-PDRB) tahun={th} ===")
    url = f"{BASE}/list/model/data/domain/1100/var/1/th/{th}"
    resp = requests.get(url, params={"key": API_KEY}, timeout=30)
    data = resp.json()
    if data.get("status") == "OK":
        vervar = data.get("vervar", [])
        turvar = data.get("turvar", [])
        dc = data.get("datacontent", {})
        print(f"  vervar: {len(vervar)}, turvar: {len(turvar)}, datacontent: {len(dc)}")
        if turvar:
            print(f"  turvar labels: {[t['label'][:40] for t in turvar[:5]]}")
        if vervar:
            print(f"  vervar labels: {[v['label'][:50] for v in vervar[:5]]}")
        if dc:
            items = list(dc.items())[:5]
            for k, v in items:
                print(f"  key={k} -> {v}")
    else:
        print(f"  Error: {data.get('status')} - {data.get('message', '')}")

# Now try TPT data - Tingkat Pengangguran Terbuka
# Based on the domain list, TPT is on domain=1100 with sub=Tenaga Kerja
# Let me try var=2,3,... for domain=1100
print("\n\n=== Trying different var values for domain=1100 tahun=2023 ===")
for var in range(1, 10):
    url = f"{BASE}/list/model/data/domain/1100/var/{var}/th/2023"
    resp = requests.get(url, params={"key": API_KEY}, timeout=30)
    data = resp.json()
    if data.get("status") == "OK":
        vervar = data.get("vervar", [])
        turvar = data.get("turvar", [])
        dc = data.get("datacontent", {})
        subject = data.get("subject", "")
        print(f"  var={var}: subject={str(subject)[:60]}, vervar={len(vervar)}, turvar={len(turvar)}, dc={len(dc)}")

# Try UMP-specific domains
print("\n\n=== Trying UMP domains ===")
# From the list, domain=3100 has UMP DKI Jakarta
for domain in ["3100", "1200", "1300"]:
    url = f"{BASE}/list/model/data/domain/{domain}/var/1/th/2023"
    resp = requests.get(url, params={"key": API_KEY}, timeout=30)
    data = resp.json()
    if data.get("status") == "OK":
        vervar = data.get("vervar", [])
        turvar = data.get("turvar", [])
        dc = data.get("datacontent", {})
        subject = data.get("subject", "")
        print(f"  domain={domain}: subject={str(subject)[:60]}, vervar={len(vervar)}, turvar={len(turvar)}, dc={len(dc)}")
