import pandas as pd

df = pd.read_csv("data/raw/bps_domain_list.csv")

nas = df[df["domain"] == "0000"]
print(f"National domain (0000): {len(nas)} variables")

keywords = {
    "TPT": "tingkat penganggur",
    "UMP": "upah minimum",
    "PDRB": ["produk domestik", "pdrb"],
}
for label, kw in keywords.items():
    if isinstance(kw, list):
        mask = nas["title"].str.join("|") if False else False
        for k in kw:
            m = nas["title"].str.contains(k, case=False, na=False)
            if "mask" in dir():
                mask = mask | m if isinstance(mask, bool) else m
            else:
                mask = m
    else:
        mask = nas["title"].str.contains(kw, case=False, na=False)
    matches = nas[mask]
    print(f"\n=== {label} ({len(matches)} matches) ===")
    for _, row in matches.iterrows():
        varid = row["var_id"]
        title = str(row["title"])[:90]
        unit = row["unit"]
        sub = row["sub_name"]
        print(f"  var_id={varid} | {title} | {unit} | sub={sub}")

print(f"\n=== Sub names in national domain ===")
print(nas["sub_name"].value_counts().head(25).to_string())
