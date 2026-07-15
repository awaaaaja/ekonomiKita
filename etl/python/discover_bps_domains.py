import pandas as pd

df = pd.read_csv("data/raw/bps_domain_list.csv")
print("Total domains:", len(df))
print("Columns:", list(df.columns))
print()

keywords = ["TPT", "UMP", "PDRB", "penganggur", "upah minimum", "produk domestik",
            "tenaga kerja", "sakernas"]
for kw in keywords:
    mask = df["title"].str.contains(kw, case=False, na=False)
    if mask.any():
        print(f"=== {kw} ({mask.sum()} results) ===")
        for _, row in df[mask].iterrows():
            print(f"  domain={row['domain']} | title={str(row['title'])[:100]} | unit={row['unit']}")
        print()
