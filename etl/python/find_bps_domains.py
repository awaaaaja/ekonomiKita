import pandas as pd

df = pd.read_csv("data/raw/bps_domain_list.csv")

keywords = {
    "TPT": ["Tingkat Pengangguran"],
    "UMP": ["Upah Minimum Provinsi", "Upah Minimum"],
    "PDRB Nasional": [
        "Produk Domestik Regional Bruto Menurut Lapangan",
        "PDRB Menurut Lapangan",
    ],
    "Sakernas": ["Sakernas"],
}

for label, kws in keywords.items():
    print(f"=== {label} ===")
    for kw in kws:
        mask = df["title"].str.contains(kw, case=False, na=False)
        if mask.any():
            subset = df[mask][["domain", "title", "unit", "sub_name"]].drop_duplicates()
            print(f'  Keyword: "{kw}" -> {len(subset)} results')
            for _, row in subset.iterrows():
                print(
                    f"    domain={row['domain']} | {str(row['title'])[:90]} | {row['unit']} | sub={row['sub_name']}"
                )
    print()
