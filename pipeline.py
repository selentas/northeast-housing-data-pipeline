import pandas as pd

census = pd.read_csv("census.csv")
fhfa = pd.read_csv("fhfa.csv")
fred = pd.read_csv("fred_housing_metrics_ma.csv")

# filter all three for Massachusetts (FIPS starting with 25)
census = census[census["FIPS"].astype(str).str.startswith("25")]
fhfa = fhfa[fhfa["FIPS"].astype(str).str.startswith("25")]
fred = fred[fred["FIPS"].astype(str).str.startswith("25")]


print("Census unique FIPS:", census["FIPS"].nunique())
print("FHFA unique FIPS:", fhfa["FIPS"].nunique())
print("Fred unique FIPS:", fred["FIPS"].nunique())

# standardize year column name
fhfa = fhfa.rename(columns={"Year": "year"})
fred["year"] = pd.to_datetime(fred["date"]).dt.year

# keep only relevant columns before merging
census = census[["FIPS", "year", "B19013_001E"]].rename(columns={"B19013_001E": "median_household_income"})
fhfa = fhfa[["FIPS", "year", "HPI"]]
fred = fred[["FIPS", "year", "metric", "value"]]

# pivot fred so each metric becomes its own column
fred = fred.pivot_table(index=["FIPS", "year"], columns="metric", values="value").reset_index()

# merge all three on FIPS and year
merged = census.merge(fhfa, on=["FIPS", "year"], how="inner")
merged = merged.merge(fred, on=["FIPS", "year"], how="left")

merged.to_csv("merged.csv", index=False)
print(f"Merged dataset: {len(merged)} rows, {len(merged.columns)} columns")
print(merged.head())
print("Merged unique FIPS:", merged["FIPS"].nunique())