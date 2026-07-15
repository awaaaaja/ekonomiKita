import requests, json

API_KEY = "8182e02e88039ee687a4704cfbf4ae8f"
BASE = "https://webapi.bps.go.id/v1/api"

resp = requests.get(
    f"{BASE}/list/model/var/domain/0000",
    params={"key": API_KEY, "page": "1"},
    timeout=30,
)
data = resp.json()
print("Keys:", list(data.keys()))
print("Status:", data.get("status"))

d = data.get("data", [])
print("data length:", len(d))
print("data[0]:", json.dumps(d[0], indent=2)[:300])

if len(d) > 1 and isinstance(d[1], list):
    items = d[1]
    print("data[1] length:", len(items))
    keywords = ["penganggur", "upah", "pdrb", "produk domestik", "tenaga kerja"]
    for item in items:
        title = str(item.get("title", "")).lower()
        for kw in keywords:
            if kw in title:
                print(
                    f"  MATCH var_id={item.get('var_id')} | {item.get('title')[:80]}"
                )
                break
