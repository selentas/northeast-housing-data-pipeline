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
    census = census[census["FIPS"].astype(str).str.startswith(northeast_prefixes)]
    fhfa = fhfa[fhfa["FIPS"].astype(str).str.startswith(northeast_prefixes)]
    fred = fred[fred["FIPS"].astype(str).str.startswith(northeast_prefixes)]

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


def validate_data(merged):
    """
    Run basic data quality checks on merged dataset.

    :param merged: DataFrame with merged data
    :return: merged DataFrame if all checks pass, raises AssertionError otherwise
    """

    # fips should be 5 digits
    assert merged["FIPS"].astype(str).str.len().eq(5).all()

    # no duplicate county-year rows
    assert merged.duplicated(subset=["FIPS", "year"]).sum() == 0

    # years in expected range
    assert merged["year"].between(2015, 2023).all()
    return merged


def main():
    census, fhfa, fred = load_data()
    census, fhfa, fred = filter_northeast(census, fhfa, fred)
    census, fhfa, fred = standardize_years(census, fhfa, fred)
    census, fhfa, fred = select_columns(census, fhfa, fred)
    fred = pivot_fred(fred)
    merged = merge_data(census, fhfa, fred)
    merged = validate_data(merged)
    save_merged(merged)


if __name__ == "__main__":
    main()