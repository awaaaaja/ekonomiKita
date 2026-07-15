import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

# Test list of available domains/tables
print("=== List model/domain ===")
url = f"{BASE}/list/model/domain"
resp = requests.get(url, params={"key": API_KEY}, timeout=30)
print(f"Status: {resp.status_code}")
data = resp.json()
print(f"Status msg: {data.get('status', 'N/A')}")
if data.get("status") == "OK":
    domains = data.get("data", [])
    print(f"Total domains: {len(domains)}")
    # Find relevant domains
    for d in domains[:5]:
        print(f"  {d}")
    # Search for specific keywords
    for d in domains:
        title = str(d.get("title", "")).lower()
        if any(kw in title for kw in ["penganggur", "upah minimum", "pdrb menurut lapangan"]):
            print(f"  MATCH: {d}")
else:
    print(json.dumps(data, indent=2)[:1000])
