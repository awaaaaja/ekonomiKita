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

# Check raw response structure
print("=== Subjects for domain=0000 ===")
data = api_get("list/model/var/domain/0000", {"area": "1"})
print(json.dumps(data, indent=2)[:3000])

# Try fetching domain list for provinces
print("\n\n=== Provinces list ===")
data = api_get("domain/type/prov")
print(json.dumps(data, indent=2)[:2000])
