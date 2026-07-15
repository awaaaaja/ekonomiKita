import pandas as pd

df = pd.read_csv("data/raw/bps_domain_list.csv")
df["domain_str"] = df["domain"].astype(str)

# Search in domain=0 (generic/national indicators)
dom0 = df[df["domain_str"] == "0"]
print(f"Domain=0 entries: {len(dom0)}")

keywords = {
    "TPT (Pengangguran)": ["penganggur", "tpt"],
    "UMP (Upah)": ["upah minimum", "ump"],
    "PDRB": ["pdrb", "produk domestik"],
    "Tenaga Kerja": ["tenaga kerja", "sakernas"],
}
for label, kws in keywords.items():
    mask = dom0["title"].str.join("|") if False else None
    for kw in kws:
        m = dom0["title"].str.contains(kw, case=False, na=False)
        mask = m if mask is None else mask | m
    matches = dom0[mask].drop_duplicates(subset=["var_id"])
    print(f"\n=== {label} ({len(matches)} matches) ===")
    for _, row in matches.iterrows():
        print(f"  var_id={row['var_id']} | {str(row['title'])[:100]} | {row['unit']}")

# Also check specific province domains for PDRB by sector
print("\n\n=== PDRB per province domain ===")
for dom in ["1100", "1200", "3100", "3200"]:
    prov = df[df["domain_str"] == dom]
    mask = prov["title"].str.contains("pdrb|produk domestik", case=False, na=False)
    matches = prov[mask]
    print(f"\nDomain {dom}: {len(matches)} matches")
    for _, row in matches.iterrows():
        print(f"  var_id={row['var_id']} | {str(row['title'])[:100]}")

# Count by domain  
print("\n\n=== Domain distribution ===")
for dom, cnt in sorted(df["domain_str"].value_counts().head(20).items()):
    print(f"  domain={dom}: {cnt} vars")
