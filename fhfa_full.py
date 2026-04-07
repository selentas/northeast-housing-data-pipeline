import pandas as pd

df = pd.read_csv("hpi_at_county.csv", skiprows=5)
print(df.columns.tolist())


# filter for New England states by their FIPS codes
# New England states: Maine, New Hampshire, Vermont, Massachusetts, Rhode Island, and Connecticut
df["FIPS"] = df["FIPS code"].astype(str).str.zfill(5)
df = df[df["FIPS"].str.startswith(("23", "25", "50", "09", "44", "33"))]
df["FIPS"] = df["FIPS"].astype(int)

df.to_csv("fhfa.csv", index=False)
print("Saved fhfa.csv")