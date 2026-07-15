import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

def fetch(domain, var, tahun):
    # Use the simpler query-param format that worked in test_bps_api3.py
    url = f"{BASE}/list/model/data/domain/{domain}/var/{var}/th/{tahun}"
    resp = requests.get(url, params={"key": API_KEY}, timeout=60)
    if resp.status_code != 200:
        print(f"  HTTP {resp.status_code}")
        return None
    data = resp.json()
    if data.get("status") != "OK":
        print(f"  API Error: {data.get('message', 'unknown')}")
        return None
    return data


def parse_tpt_ump(data, var):
    dc = data.get("datacontent", {})
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    tahun_list = data.get("tahun", [])
    if not dc:
        print(f"  No datacontent")
        return None

    vervar_map = {str(v["val"]): v.get("label", str(v["val"])) for v in vervar}
    turvar_map = {str(t["val"]): t.get("label", str(t["val"])) for t in turvar}
    tahun_map = {str(t["val"]): t.get("label", str(t["val"])) for t in tahun_list}

    print(f"  vervar={len(vervar)}, turvar={len(turvar)}, tahun={len(tahun_list)}, dc_entries={len(dc)}")
    if vervar:
        print(f"  vervar samples: {[(v['val'], v.get('label','')[:40]) for v in vervar[:3]]}")
    if turvar:
        print(f"  turvar samples: {[(t['val'], t.get('label','')[:40]) for t in turvar[:3]]}")
    if tahun_list:
        print(f"  tahun samples: {tahun_list[:3]}")
    if dc:
        items = list(dc.items())[:3]
        print(f"  dc samples: {items}")

    rows = []
    for key, value in dc.items():
        key_str = str(key)
        # Key format: vervar_id + var + turvar_id + year_val
        # We know var from the input
        var_str = str(var)
        # Try to find var in key
        idx = key_str.find(var_str)
        if idx < 0:
            continue
        vervar_id = key_str[:idx]
        rest = key_str[idx + len(var_str):]
        # rest is either turvar_id alone or turvar_id + year
        # Try extracting year from end
        year_val = None
        for tv, tl in sorted(tahun_map.items(), key=lambda x: -len(x[0])):
            if rest.endswith(tv):
                year_val = tl
                turvar_id = rest[:-len(tv)]
                break
        if year_val is None:
            year_val = tahun_map.get(list(tahun_map.keys())[0], "") if tahun_map else ""
            turvar_id = rest

        prov = vervar_map.get(vervar_id, vervar_id)
        tur = turvar_map.get(turvar_id, turvar_id)

        rows.append({
            "provinsi": prov,
            "tahun": year_val,
            "nilai": value,
            "turvar": tur,
        })

    if not rows:
        return None
    df = pd.DataFrame(rows)
    df["nilai"] = pd.to_numeric(df["nilai"], errors="coerce")
    return df


# === TPT: domain=0, var=543 ===
print("=== TPT (domain=0, var=543) ===")
for th in ["2023", "2022", "2021", "2020"]:
    print(f"\n  Tahun {th}:")
    data = fetch("0", "543", th)
    if data:
        df = parse_tpt_ump(data, "543")
        if df is not None and len(df) > 0:
            print(f"    Rows: {len(df)}")
            print(f"    Provinces: {df['provinsi'].nunique()}")
            print(df[["provinsi", "tahun", "nilai"]].head(15).to_string())
            fname = f"data/raw/tpt_{th}.csv"
            df.to_csv(fname, index=False)
            print(f"    -> {fname}")
        else:
            print(f"    No data parsed")

# === UMP: domain=0, var=220 ===
print("\n\n=== UMP (domain=0, var=220) ===")
for th in ["2023", "2022", "2021", "2020"]:
    print(f"\n  Tahun {th}:")
    data = fetch("0", "220", th)
    if data:
        df = parse_tpt_ump(data, "220")
        if df is not None and len(df) > 0:
            print(f"    Rows: {len(df)}")
            print(f"    Provinces: {df['provinsi'].nunique()}")
            print(df[["provinsi", "tahun", "nilai"]].head(15).to_string())
            fname = f"data/raw/ump_{th}.csv"
            df.to_csv(fname, index=False)
            print(f"    -> {fname}")
        else:
            print(f"    No data parsed")
