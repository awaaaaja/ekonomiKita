import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

def api_get(endpoint, params=None):
    if params is None:
        params = {}
    params["key"] = API_KEY
    url = f"{BASE}/{endpoint}"
    resp = requests.get(url, params=params, timeout=30)
    return resp.json()

# Search all subjects in national domain (0000) for keywords
keywords = ["tingkat pengangguran", "upah minimum", "pdrb", "produk domestik"]
print("=== Searching national domain (0000) for relevant indicators ===")

# Get all subjects - need to paginate
page = 1
found = []
while page <= 5:
    data = api_get("list/model/var/domain/0000", {"page": str(page)})
    if data.get("status") != "OK":
        break
    subjects = data.get("data", [])
    if len(subjects) < 2:
        break
    actual_data = subjects[1] if len(subjects) > 1 and isinstance(subjects[1], list) else []
    if not actual_data:
        break
    for s in actual_data:
        title = str(s.get("title", "")).lower()
        for kw in keywords:
            if kw in title:
                found.append(s)
                break
    page += 1

print(f"Found {len(found)} matching indicators:")
for s in found:
    print(f"  var_id={s.get('var_id')} | title={str(s.get('title'))[:100]} | unit={s.get('unit')} | sub={s.get('sub_name')}")

# For the matched variables, try fetching data
print("\n=== Attempting to fetch data for found variables ===")
for s in found[:5]:
    var_id = s.get("var_id")
    print(f"\n  var_id={var_id} ({str(s.get('title'))[:60]}...)")
    try:
        data = api_get(f"list/model/data/domain/0000/var/{var_id}/th/2023")
        if data.get("status") == "OK":
            vervar = data.get("vervar", [])
            turvar = data.get("turvar", [])
            dc = data.get("datacontent", {})
            print(f"    vervar={len(vervar)}, turvar={len(turvar)}, datacontent={len(dc)}")
            if vervar:
                for v in vervar[:5]:
                    print(f"      vervar: {v}")
            if dc:
                items = list(dc.items())[:3]
                for k, v in items:
                    print(f"      data: {k} -> {v}")
    except Exception as e:
        print(f"    Error: {e}")
