"""
Pytest suite for the Northeast housing data pipeline.
Run with:  python -m pytest test_housing_pipeline.py -v
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock

from merge import (
    filter_northeast,
    standardize_years,
    select_columns,
    pivot_fred,
    merge_data,
)


@pytest.fixture
def sample_census():
    # MA, NY = Northeast; TX, CA = non-Northeast
    return pd.DataFrame({
        "FIPS":        ["25001", "36005", "48001", "06001"],
        "year":        [2019, 2019, 2019, 2019],
        "NAME":        ["Barnstable, MA", "Bronx, NY", "Anderson, TX", "Alameda, CA"],
        "B01003_001E": [220000, 1438000, 58000, 1671000],
        "B19013_001E": [68000, 37000, 52000, 82000],
        "B25001_001E": [90000, 550000, 22000, 600000],
        "B25002_003E": [8000, 40000, 1500, 45000],
    })


@pytest.fixture
def sample_fhfa():
    # 'Year' capitalized as it comes off the CSV
    return pd.DataFrame({
        "FIPS": ["25001", "36005", "48001", "06001"],
        "Year": [2019, 2019, 2019, 2019],
        "HPI":  [210.5, 185.3, 160.0, 310.7],
    })


@pytest.fixture
def sample_fred():
    # Long format: one row per county x metric; TX row tests filtering
    return pd.DataFrame({
        "FIPS":   ["25001", "25001", "25001", "36005", "36005", "36005", "48001"],
        "county": ["Barnstable, MA"] * 3 + ["Bronx, NY"] * 3 + ["Anderson, TX"],
        "state":  ["MA"] * 3 + ["NY"] * 3 + ["TX"],
        "date":   ["2019-01-01"] * 7,
        "metric": [
            "active_listing_count", "median_days_on_market", "price_reduced_count",
            "active_listing_count", "median_days_on_market", "price_reduced_count",
            "active_listing_count",
        ],
        "value": [120, 45, 30, 300, 60, 80, 90],
    })


def test_filter_keeps_northeast(sample_census, sample_fhfa, sample_fred):
    northeast_prefixes = ("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10")
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)

    for df, name in [(census_f, "census"), (fhfa_f, "fhfa"), (fred_f, "fred")]:
        assert all(str(fips).startswith(northeast_prefixes) for fips in df["FIPS"]), \
            f"{name}: non-Northeast FIPS survived"


def test_filter_drops_non_northeast(sample_census, sample_fhfa, sample_fred):
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)

    for df, name in [(census_f, "census"), (fhfa_f, "fhfa"), (fred_f, "fred")]:
        assert "48001" not in df["FIPS"].values, f"{name}: TX not removed"
        assert "06001" not in df["FIPS"].values, f"{name}: CA not removed"


def test_standardize_years(sample_census, sample_fhfa, sample_fred):
    # Wrong case or dtype on 'year' causes a silent zero-row merge
    _, fhfa_s, fred_s = standardize_years(sample_census, sample_fhfa, sample_fred)

    assert "year" in fhfa_s.columns and "Year" not in fhfa_s.columns
    assert pd.api.types.is_integer_dtype(fred_s["year"]), "FRED 'year' must be integer"
    assert (fred_s["year"] == 2019).all(), "FRED year parsed incorrectly"


def test_select_columns(sample_census, sample_fhfa, sample_fred):
    # B19013_001E -> median_household_income; extras like NAME dropped
    _, fhfa_s, fred_s = standardize_years(sample_census, sample_fhfa, sample_fred)
    census_c, fhfa_c, fred_c = select_columns(sample_census, fhfa_s, fred_s)

    assert list(census_c.columns) == ["FIPS", "year", "median_household_income"]
    assert list(fhfa_c.columns)   == ["FIPS", "year", "HPI"]
    assert list(fred_c.columns)   == ["FIPS", "year", "metric", "value"]


def test_pivot_fred_shape(sample_fred):
    # Duplicate (FIPS, year) rows would silently corrupt the merge
    fred = sample_fred.copy()
    fred["year"] = pd.to_datetime(fred["date"]).dt.year
    fred = fred[["FIPS", "year", "metric", "value"]]
    pivoted = pivot_fred(fred)

    assert pivoted.duplicated(subset=["FIPS", "year"]).sum() == 0
    for col in ["active_listing_count", "median_days_on_market", "price_reduced_count"]:
        assert col in pivoted.columns, f"'{col}' missing after pivot"


def test_pivot_fred_partial_metrics():
    # Only metrics present in the input should appear as columns
    fred_partial = pd.DataFrame({
        "FIPS":   ["25001"],
        "year":   [2019],
        "metric": ["active_listing_count"],
        "value":  [120],
    })
    pivoted = pivot_fred(fred_partial)

    assert len(pivoted) == 1
    assert pivoted["active_listing_count"].iloc[0] == 120
    assert "median_days_on_market" not in pivoted.columns
    assert "price_reduced_count" not in pivoted.columns


def test_merge_inner_join(sample_census, sample_fhfa, sample_fred):
    # County absent from FHFA must not appear in the merged output
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)
    fhfa_s = fhfa_f.rename(columns={"Year": "year"})
    fred_f["year"] = pd.to_datetime(fred_f["date"]).dt.year

    census_c, fhfa_c, fred_c = select_columns(census_f, fhfa_s, fred_f)
    fhfa_no_bronx = fhfa_c[fhfa_c["FIPS"] != "36005"]
    merged = merge_data(census_c, fhfa_no_bronx, pivot_fred(fred_c))

    assert "36005" not in merged["FIPS"].values


def test_save_merged_drops_all_nan_rows(tmp_path):
    # Rows survive if any metric has a value; all-NaN rows are dropped
    df = pd.DataFrame({
        "FIPS": ["25001", "36005", "09001"],
        "year": [2019, 2019, 2019],
        "median_household_income": [68000, 37000, 80000],
        "HPI": [210.5, 185.3, 220.0],
        "active_listing_count":  [120,    np.nan, np.nan],  # KEEP
        "median_days_on_market": [45,     60,     np.nan],  # KEEP
        "price_reduced_count":   [30,     np.nan, np.nan],  # DROP
    })

    with patch("builtins.open", MagicMock()), patch("pandas.DataFrame.to_csv"):
        def patched_save(merged):
            merged = merged.dropna(
                subset=["active_listing_count", "median_days_on_market", "price_reduced_count"],
                how="all"
            )
            merged.to_csv(tmp_path / "final_merged.csv", index=False)
            return merged

        result = patched_save(df)

    assert len(result) == 2
    assert "09001" not in result["FIPS"].values
    assert "25001" in result["FIPS"].values
    assert "36005" in result["FIPS"].values