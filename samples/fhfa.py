import pandas as pd

df = pd.read_csv("hpi_at_county.csv", skiprows=5)
print(df.columns.tolist())


# filter for Massachusetts counties (FIPS codes starting with 25)
df["FIPS"] = df["FIPS code"].astype(str).str.zfill(5)
df = df[df["FIPS"].str.startswith("25")]
df["FIPS"] = df["FIPS"].astype(int)

df_sample = df.head(100)
df_sample.to_csv("fhfa_sample.csv", index=False)
print("Saved fhfa_sample.csv")
