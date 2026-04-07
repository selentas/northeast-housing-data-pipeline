import pandas as pd

df = pd.read_csv("hpi_at_county.csv", skiprows=5)
print(df.columns.tolist())


# filter for Northeast states by their FIPS codes
# New England states: Maine, New Hampshire, Vermont, Massachusetts, Rhode Island, Connecticut,
#  New York, New Jersey, Pennsylvania, Maryland, and Deleware
df["FIPS"] = df["FIPS code"].astype(str).str.zfill(5)
df = df[df["FIPS"].str.startswith(("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10"))]
df["FIPS"] = df["FIPS"].astype(int)

df.to_csv("fhfa.csv", index=False)
print("Saved fhfa.csv")