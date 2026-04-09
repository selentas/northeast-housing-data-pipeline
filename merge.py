"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: merge.py (2 of 2 files in data layer)
Merges the three datasets (census, fhfa, and fred) into a single dataset for analysis and visualization in the application layer.
""" 

import pandas as pd


def load_data():
    """Load the three source datasets from CSV files."""
    census = pd.read_csv("census.csv")
    fhfa = pd.read_csv("fhfa.csv")
    fred = pd.read_csv("fred_housing_metrics_northeast.csv")
    return census, fhfa, fred


def filter_northeast(census, fhfa, fred):
    """Filter all three datasets to Northeast states by FIPS code prefix."""
    census = census[census["FIPS"].astype(str).str.startswith(("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10"))]
    fhfa = fhfa[fhfa["FIPS"].astype(str).str.startswith(("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10"))]
    fred = fred[fred["FIPS"].astype(str).str.startswith(("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10"))]
    return census, fhfa, fred


def standardize_years(census, fhfa, fred):
    """Standardize the year column across all three datasets."""
    fhfa = fhfa.rename(columns={"Year": "year"})
    fred["year"] = pd.to_datetime(fred["date"]).dt.year
    return census, fhfa, fred


def select_columns(census, fhfa, fred):
    """Keep only relevant columns before merging."""
    census = census[["FIPS", "year", "B19013_001E"]].rename(columns={"B19013_001E": "median_household_income"})
    fhfa = fhfa[["FIPS", "year", "HPI"]]
    fred = fred[["FIPS", "year", "metric", "value"]]
    return census, fhfa, fred


def pivot_fred(fred):
    """Pivot fred so each metric becomes its own column."""
    fred = fred.pivot_table(index=["FIPS", "year"], columns="metric", values="value").reset_index()
    return fred


def merge_data(census, fhfa, fred):
    """Merge all three datasets on FIPS and year."""
    merged = census.merge(fhfa, on=["FIPS", "year"], how="inner")
    merged = merged.merge(fred, on=["FIPS", "year"], how="left")
    return merged


def save_merged(merged):
    """Drop rows missing all FRED metrics, save to CSV, and print a summary."""
    merged = merged.dropna(subset=["active_listing_count", "median_days_on_market", "price_reduced_count"], how="all")
    merged.to_csv("final_merged.csv", index=False)
    print(f"Merged dataset: {len(merged)} rows, {len(merged.columns)} columns")
    print(merged.head())
    print("Saved final_merged.csv")


def main():
    census, fhfa, fred = load_data()
    census, fhfa, fred = filter_northeast(census, fhfa, fred)
    census, fhfa, fred = standardize_years(census, fhfa, fred)
    census, fhfa, fred = select_columns(census, fhfa, fred)
    fred = pivot_fred(fred)
    merged = merge_data(census, fhfa, fred)
    save_merged(merged)


if __name__ == "__main__":
    main()