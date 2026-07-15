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

# 1. List subjects for national domain (0000)
print("=== Subjects for domain=0000 (Nasional) ===")
data = api_get("list/model/var/domain/0000", {"area": "1"})
if data.get("status") == "OK":
    subjects = data.get("data", [])
    print(f"Total subjects: {len(subjects)}")
    # Search for TPT, UMP, PDRB
    keywords = ["penganggur", "upah", "produk domestik", "tenaga kerja"]
    seen = set()
    for s in subjects:
        title = str(s.get("title", "")).lower()
        for kw in keywords:
            if kw in title:
                key = s.get("var_id", "")
                if key not in seen:
                    seen.add(key)
                    print(f"  var_id={s.get('var_id')} | title={s.get('title')[:80]} | sub={s.get('sub_name')}")
                break
else:
    print(f"Error: {data}")

# 2. List vertical variables for domain=0000
print("\n=== Vertical variables for domain=0000 ===")
data = api_get("list/model/vervar/domain/0000")
if data.get("status") == "OK":
    vervars = data.get("data", [])
    print(f"Total vervar: {len(vervars)}")
    for v in vervars[:10]:
        print(f"  {v}")
else:
    print(f"Error: {data}")
