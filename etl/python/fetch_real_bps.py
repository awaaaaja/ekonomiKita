import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("BPS_API_KEY", "")
BASE = "https://webapi.bps.go.id/v1/api"

def fetch(domain, var, tahun):
    url = (
        f"{BASE}/list/model/data/perpage/100000/lang/ind/"
        f"domain/{domain}/key/{API_KEY}/keyword//page/1/var/{var}/th/{tahun}"
    )
    resp = requests.get(url, timeout=60)
    if resp.status_code != 200:
        print(f"  HTTP {resp.status_code}")
        return None
    data = resp.json()
    if data.get("status") != "OK":
        print(f"  API Error: {data.get('message', 'unknown')}")
        return None
    return data

def parse_to_df(data, prov_name=None):
    dc = data.get("datacontent", {})
    vervar = data.get("vervar", [])
    turvar = data.get("turvar", [])
    tahun_list = data.get("tahun", [])
    if not dc or not vervar:
        print(f"  No data content or vervar")
        return None

    vervar_map = {str(v["val"]): v["label"] for v in vervar}
    turvar_map = {str(t["val"]): t.get("label", "") for t in turvar}
    tahun_map = {str(t["val"]): t.get("label", str(t["val"])) for t in tahun_list}

    rows = []
    for key, value in dc.items():
        # Key format from BPS: id_vervar + var + id_turvar + tahun_val
        # var is always 1 char, id_vervar and id_turvar can be 1-3 chars
        # Heuristic parsing based on known patterns
        # Try: find the year suffix first
        yr = None
        for t_val, t_label in tahun_map.items():
            if key.endswith(t_val):
                yr = t_label
                rest = key[: -len(t_val)]
                break
        if yr is None:
            continue
        # Now split rest into vervar + var + turvar
        # var is known to be 1 digit from the request
        # The format is: vervar_id + var + turvar_id
        # We know var is 1 char, but we need to figure out vervar vs turvar split
        if len(rest) >= 2:
            # Try splitting: first char(s) = vervar, last char(s) = turvar, middle = var
            # Since var is 1, look for "1" in the middle
            # Heuristic: rest is vervar + "1" + turvar
            var_pos = rest.find("1")
            if var_pos >= 0:
                vervar_id = rest[:var_pos]
                turvar_id = rest[var_pos + 1:]
                prov_label = vervar_map.get(vervar_id, vervar_id)
                tur_label = turvar_map.get(turvar_id, turvar_id)
                rows.append({
                    "provinsi": prov_label,
                    "tahun": yr,
                    "nilai": value,
                    "turvar": tur_label,
                })
        else:
            rows.append({"provinsi": rest, "tahun": yr, "nilai": value})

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
        df = parse_to_df(data)
        if df is not None:
            print(f"    Rows: {len(df)}")
            print(f"    Provinces: {df['provinsi'].nunique()}")
            print(df.head(10).to_string())
            # Save
            fname = f"data/raw/tpt_{th}.csv"
            df.to_csv(fname, index=False)
            print(f"    Saved to {fname}")


# === UMP: domain=0, var=220 ===
print("\n\n=== UMP (domain=0, var=220) ===")
for th in ["2023", "2022", "2021", "2020"]:
    print(f"\n  Tahun {th}:")
    data = fetch("0", "220", th)
    if data:
        df = parse_to_df(data)
        if df is not None:
            print(f"    Rows: {len(df)}")
            print(f"    Provinces: {df['provinsi'].nunique()}")
            print(df.head(10).to_string())
            fname = f"data/raw/ump_{th}.csv"
            df.to_csv(fname, index=False)
            print(f"    Saved to {fname}")


# === PDRB: domain=0, var=75 (national PDRB) ===
print(f"\n\n=== PDRB (domain=0, var=75) ===")
data = fetch("0", "75", "2023")
if data:
    df = parse_to_df(data)
    if df is not None:
        print(f"    Rows: {len(df)}")
        print(df.head(10).to_string())
