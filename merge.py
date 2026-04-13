"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: merge.py (2 of 2 files in data layer)
Merges the three datasets (census, fhfa, and fred) into a single dataset for analysis and visualization in the application layer.
""" 

import pandas as pd


def load_data():
    """
    Load the three source datasets from CSV files.

    :param: none
    :return: census, fhfa, fred DataFrames
    """

    # load each dataset from the data folder
    census = pd.read_csv("census.csv")
    fhfa = pd.read_csv("fhfa.csv")
    fred = pd.read_csv("fred_housing_metrics_northeast.csv")

    # return all datasets
    return census, fhfa, fred


def filter_northeast(census, fhfa, fred):
    """
    Filter all three datasets to Northeast states by FIPS code prefix.

    :param census: DataFrame with census data
    :param fhfa: DataFrame with FHFA data
    :param fred: DataFrame with FRED data
    :return: filtered census, fhfa, fred DataFrames
    """

    # variable to store northeast FIPS prefixes for filtering
    northeast_prefixes = ("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10")

    # filter to have only fips for each northeast state
    census = census[census["FIPS"].astype(str).str.zfill(5).str.startswith(northeast_prefixes)]
    fhfa = fhfa[fhfa["FIPS"].astype(str).str.zfill(5).str.startswith(northeast_prefixes)]
    fred = fred[fred["FIPS"].astype(str).str.zfill(5).str.startswith(northeast_prefixes)]

    # return the filtered datasets
    return census, fhfa, fred


def standardize_years(census, fhfa, fred):
    """
    Standardize the year column across all three datasets.

    :param census: DataFrame with census data
    :param fhfa: DataFrame with FHFA data
    :param fred: DataFrame with FRED data
    :return: census, fhfa, fred DataFrames with standardized year columns
    """

    # use consistent "year" column name
    fhfa = fhfa.rename(columns={"Year": "year"})

    # extract year from fred date column
    fred["year"] = pd.to_datetime(fred["date"]).dt.year
    return census, fhfa, fred


def select_columns(census, fhfa, fred):
    """
    Keep only relevant columns before merging.

    :param census: DataFrame with census data
    :param fhfa: DataFrame with FHFA data
    :param fred: DataFrame with FRED data
    :return: census, fhfa, fred DataFrames with only necessary columns
    """

    # Keep fips, year, and median income from census
    census = census[["FIPS", "year", "B19013_001E"]].rename(columns={"B19013_001E": "median_household_income"})

    # Keep fips, year, and house price index from FHFA
    fhfa = fhfa[["FIPS", "year", "HPI"]]

    # Keep fips, year, metric type, and value from FRED
    fred = fred[["FIPS", "year", "metric", "value"]]
    return census, fhfa, fred


def pivot_fred(fred):
    """
    Pivot fred so each metric becomes its own column.

    :param fred: DataFrame with FRED data in long format
    :return: fred DataFrame in wide format with one row per (FIPS, year
    """

    # convert from long format (one row per metric) to wide (one row per FIPS-year, one column per metric)
    fred = fred.pivot_table(index=["FIPS", "year"], columns="metric", values="value").reset_index()
    return fred


def merge_data(census, fhfa, fred):
    """
    Merge all three datasets on FIPS and year.

    :param census: DataFrame with census data
    :param fhfa: DataFrame
    :param fred: DataFrame with FRED data (already pivoted to wide format)
    :return: merged DataFrame with all three datasets combined
    """

    # Merge census and FHFA using inner join (keep only matching FIPS-year pairs)
    merged = census.merge(fhfa, on=["FIPS", "year"], how="inner")

    # Merge FRED data using left join (retain all rows, allow missing FRED values)
    merged = merged.merge(fred, on=["FIPS", "year"], how="left")
    return merged


def save_merged(merged):
    """
    Drop rows missing all FRED metrics, save to CSV, and print a summary.

    param merged: merged DataFrame with all three datasets

    return: None
    """

    # drop rows where all fred metrics are missing
    merged = merged.dropna(subset=["active_listing_count", "median_days_on_market", "price_reduced_count"], how="all")

    # save final dataset to CSV
    merged.to_csv("final_merged.csv", index=False)
    print(f"Merged dataset: {len(merged)} rows, {len(merged.columns)} columns")

    # print summary information
    print(merged.head())
    print("Saved final_merged.csv")

def add_urban_rural(merged):
    """
    Add urban/rural classification to merged dataset using 2023 USDA Rural-Urban Continuum Codes.
    Codes 1-3 are metro (urban); codes 4-9 are nonmetro (rural). Applied as a fixed county
    attribute across the full 2015-2023 study period.

    :param merged: merged DataFrame
    :return: merged DataFrame with urban_rural column added
    """

    # load rucc file with latin-1 encoding to handle special characters in county names
    rucc = pd.read_csv("Ruralurbancontinuumcodes2023.csv", encoding="latin-1")

    # filter to just the RUCC_2023 rows
    rucc = rucc[rucc["Attribute"] == "RUCC_2023"][["FIPS", "Value"]]

    # standardize FIPS as 5-digit string
    rucc["FIPS"] = rucc["FIPS"].astype(str).str.zfill(5)

    # convert Value to numeric to allow comparison
    rucc["Value"] = pd.to_numeric(rucc["Value"], errors="coerce")

    # classify as urban (codes 1-3) or rural (codes 4-9)
    rucc["urban_rural"] = rucc["Value"].apply(lambda x: "urban" if x <= 3 else "rural")
    rucc = rucc[["FIPS", "urban_rural"]]

    # remap CT planning region FIPS to county FIPS (Capitol/09110 excluded)
    ct_rucc_map = {
        "09120": "09001", "09190": "09001",  # Fairfield
        "09130": "09007",                    # Middlesex
        "09140": "09009", "09170": "09009",  # New Haven
        "09150": "09015",                    # Windham
        "09160": "09005",                    # Litchfield
        "09180": "09011",                    # New London
    }
    rucc["FIPS"] = rucc["FIPS"].replace(ct_rucc_map)
    rucc = rucc.groupby("FIPS", as_index=False)["urban_rural"].agg(lambda x: x.mode()[0])

    # ensure FIPS is string on both sides before merging
    # ensure FIPS is string on both sides before merging
    merged["FIPS"] = merged["FIPS"].astype(str).str.zfill(5)
    rucc["FIPS"] = rucc["FIPS"].astype(str).str.zfill(5)

    # left join to preserve all merged rows even if rucc code is missing
    merged = merged.merge(rucc, on="FIPS", how="left")
    return merged

def validate_data(merged):
    """
    Run basic data quality checks on merged dataset.

    :param merged: DataFrame with merged data
    :return: merged DataFrame if all checks pass, raises AssertionError otherwise
    """

    # FIPS should be present and 5 digits long
    assert merged["FIPS"].notna().all(), "Missing FIPS values found"
    assert merged["FIPS"].astype(str).str.zfill(5).str.len().eq(5).all(), "Invalid FIPS codes found"

    # year should be present and in expected range
    assert merged["year"].notna().all(), "Missing year values found"
    assert merged["year"].between(2015, 2023).all(), "Unexpected year values found"

    # there should be no duplicate county-year rows
    assert merged.duplicated(subset=["FIPS", "year"]).sum() == 0, "Duplicate FIPS-year rows found"

    # key analysis columns should be present
    required_cols = [
        "median_household_income",
        "HPI",
        "active_listing_count",
        "median_days_on_market",
        "price_reduced_count",
        "urban_rural"
    ]
    for col in required_cols:
        assert col in merged.columns, f"Missing required column: {col}"

    # urban_rural should only contain expected values
    valid_labels = {"urban", "rural"}
    actual_labels = set(merged["urban_rural"].dropna().unique())
    assert actual_labels.issubset(valid_labels), f"Unexpected urban_rural values: {actual_labels - valid_labels}"

    return merged


def main():
    census, fhfa, fred = load_data()
    census, fhfa, fred = filter_northeast(census, fhfa, fred)
    census, fhfa, fred = standardize_years(census, fhfa, fred)
    census, fhfa, fred = select_columns(census, fhfa, fred)
    fred = pivot_fred(fred)
    merged = merge_data(census, fhfa, fred)
    merged = add_urban_rural(merged)
    merged = validate_data(merged)
    save_merged(merged)


if __name__ == "__main__":
    main()