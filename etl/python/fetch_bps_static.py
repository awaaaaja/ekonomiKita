import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

def fetch_list(endpoint, params=None):
    if params is None:
        params = {}
    params["key"] = API_KEY
    resp = requests.get(f"{BASE}/{endpoint}", params=params, timeout=60)
    if resp.status_code != 200:
        return None
    data = resp.json()
    if data.get("status") != "OK":
        return None
    return data

# List static tables in national domain
print("=== Static tables in domain=0000 (Nasional) ===")
data = fetch_list("list/model/statictable/domain/0000")
if data:
    items = data.get("data", [])
    if len(items) >= 2 and isinstance(items[1], list):
        tables = items[1]
        print(f"Total: {items[0].get('total', '?')} tables (showing page 1)")
        keywords = ["penganggur", "upah minimum", "pdrb", "produk domestik"]
        for t in tables:
            title = str(t.get("title", "")).lower()
            for kw in keywords:
                if kw in title:
                    tid = t.get("table_id", "")
                    subj = t.get("subj", "")
                    print(f"  table_id={tid} | {t.get('title')[:90]} | subj={subj}")
                    break

# Also check per-province static tables
print("\n=== Static tables in Aceh (1100) ===")
data = fetch_list("list/model/statictable/domain/1100")
if data:
    items = data.get("data", [])
    if len(items) >= 2 and isinstance(items[1], list):
        tables = items[1]
        print(f"Total: {items[0].get('total', '?')}")
        keywords = ["penganggur", "tpt", "upah", "ump", "pdrb"]
        for t in tables:
            title = str(t.get("title", "")).lower()
            for kw in keywords:
                if kw in title:
                    tid = t.get("table_id", "")
                    print(f"  table_id={tid} | {t.get('title')[:100]}")
                    break

# Try to view a static table
print("\n=== Trying to view a static table ===")
for tid in ["2000458", "2000459"]:
    print(f"\n  table_id={tid}:")
    try:
        data = fetch_list(f"view/model/statictable/domain/0000/id/{tid}")
        if data:
            print(f"  Keys: {list(data.keys())}")
            html = data.get("data", {}).get("table", "")
            if html:
                print(f"  HTML length: {len(html)} chars")
                dfs = pd.read_html(html)
                print(f"  Parsed {len(dfs)} tables")
                for i, df in enumerate(dfs[:2]):
                    print(f"  Table {i}: {df.shape}")
                    print(df.head(10).to_string())
    except Exception as e:
        print(f"  Error: {e}")
