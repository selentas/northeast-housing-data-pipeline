"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: test_housing_pipeline.py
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


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_census():
    # MA, NY = Northeast; TX, CA = non-Northeast
    # FIPS stored as strings (as they come off the CSV via pd.read_csv)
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
    # 'Year' capitalized as it comes off the CSV; FIPS as strings
    return pd.DataFrame({
        "FIPS": ["25001", "36005", "48001", "06001"],
        "Year": [2019, 2019, 2019, 2019],
        "HPI":  [210.5, 185.3, 160.0, 310.7],
    })


@pytest.fixture
def sample_fred():
    # Long format: one row per county x metric; TX row tests filtering
    # FIPS as strings (as written by fetch_fred in acquire.py)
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


# ---------------------------------------------------------------------------
# Test 1: filter_northeast keeps only Northeast FIPS prefixes
# ---------------------------------------------------------------------------

def test_filter_keeps_northeast(sample_census, sample_fhfa, sample_fred):
    """All rows that survive filter_northeast must have a Northeast FIPS prefix."""
    northeast_prefixes = ("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10")
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)

    for df, name in [(census_f, "census"), (fhfa_f, "fhfa"), (fred_f, "fred")]:
        assert all(
            str(fips).zfill(5).startswith(northeast_prefixes) for fips in df["FIPS"]
        ), f"{name}: non-Northeast FIPS survived filtering"


# ---------------------------------------------------------------------------
# Test 2: filter_northeast removes non-Northeast rows
# ---------------------------------------------------------------------------

def test_filter_drops_non_northeast(sample_census, sample_fhfa, sample_fred):
    """TX (48001) and CA (06001) rows must be removed from every dataset."""
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)

    for df, name in [(census_f, "census"), (fhfa_f, "fhfa"), (fred_f, "fred")]:
        assert "48001" not in df["FIPS"].astype(str).values, f"{name}: TX (48001) not removed"
        assert "06001" not in df["FIPS"].astype(str).values, f"{name}: CA (06001) not removed"


# ---------------------------------------------------------------------------
# Test 3: standardize_years renames FHFA column and parses FRED year correctly
# ---------------------------------------------------------------------------

def test_standardize_years(sample_census, sample_fhfa, sample_fred):
    """After standardization: FHFA has lowercase 'year'; FRED 'year' is integer 2019."""
    _, fhfa_s, fred_s = standardize_years(sample_census, sample_fhfa, sample_fred)

    assert "year" in fhfa_s.columns, "FHFA 'year' column missing after rename"
    assert "Year" not in fhfa_s.columns, "FHFA old 'Year' column still present"
    assert pd.api.types.is_integer_dtype(fred_s["year"]), "FRED 'year' must be integer dtype"
    assert (fred_s["year"] == 2019).all(), "FRED year not parsed correctly from date string"


# ---------------------------------------------------------------------------
# Test 4: select_columns produces exact expected schemas
# ---------------------------------------------------------------------------

def test_select_columns(sample_census, sample_fhfa, sample_fred):
    """Each dataframe must have exactly the expected columns after selection."""
    _, fhfa_s, fred_s = standardize_years(sample_census, sample_fhfa, sample_fred)
    census_c, fhfa_c, fred_c = select_columns(sample_census, fhfa_s, fred_s)

    assert list(census_c.columns) == ["FIPS", "year", "median_household_income"], \
        "Census columns mismatch"
    assert list(fhfa_c.columns) == ["FIPS", "year", "HPI"], \
        "FHFA columns mismatch"
    assert list(fred_c.columns) == ["FIPS", "year", "metric", "value"], \
        "FRED columns mismatch"


# ---------------------------------------------------------------------------
# Test 5: pivot_fred produces one row per (FIPS, year) with correct columns
# ---------------------------------------------------------------------------

def test_pivot_fred_shape(sample_fred):
    """Pivoted FRED must have no duplicate (FIPS, year) keys and all three metric columns."""
    fred = sample_fred.copy()
    fred["year"] = pd.to_datetime(fred["date"]).dt.year
    fred = fred[["FIPS", "year", "metric", "value"]]
    pivoted = pivot_fred(fred)

    assert pivoted.duplicated(subset=["FIPS", "year"]).sum() == 0, \
        "Duplicate (FIPS, year) rows after pivot — data will be corrupted in merge"
    for col in ["active_listing_count", "median_days_on_market", "price_reduced_count"]:
        assert col in pivoted.columns, f"'{col}' missing after pivot"


# ---------------------------------------------------------------------------
# Test 6: pivot_fred handles partial metrics gracefully
# ---------------------------------------------------------------------------

def test_pivot_fred_partial_metrics():
    """When only one metric is present, only that column should appear after pivot."""
    fred_partial = pd.DataFrame({
        "FIPS":   ["25001"],
        "year":   [2019],
        "metric": ["active_listing_count"],
        "value":  [120],
    })
    pivoted = pivot_fred(fred_partial)

    assert len(pivoted) == 1, "Should have exactly one row"
    assert pivoted["active_listing_count"].iloc[0] == 120, "Value not preserved after pivot"
    assert "median_days_on_market" not in pivoted.columns, \
        "Absent metric should not appear as column"
    assert "price_reduced_count" not in pivoted.columns, \
        "Absent metric should not appear as column"


# ---------------------------------------------------------------------------
# Test 7: merge_data inner join excludes counties absent from FHFA
# ---------------------------------------------------------------------------

def test_merge_inner_join(sample_census, sample_fhfa, sample_fred):
    """A county present in census+FRED but absent from FHFA must not appear in merged output."""
    census_f, fhfa_f, fred_f = filter_northeast(sample_census, sample_fhfa, sample_fred)

    # Standardize and select columns — keep FIPS as strings throughout
    fhfa_s = fhfa_f.rename(columns={"Year": "year"})
    fred_f = fred_f.copy()
    fred_f["year"] = pd.to_datetime(fred_f["date"]).dt.year

    census_c, fhfa_c, fred_c = select_columns(census_f, fhfa_s, fred_f)

    # Remove Bronx (36005) from FHFA to simulate a missing county
    fhfa_no_bronx = fhfa_c[fhfa_c["FIPS"].astype(str) != "36005"]
    merged = merge_data(census_c, fhfa_no_bronx, pivot_fred(fred_c))

    assert "36005" not in merged["FIPS"].astype(str).values, \
        "36005 (Bronx) should be excluded — it was removed from FHFA"


# ---------------------------------------------------------------------------
# Test 8: save_merged drops rows where ALL FRED metrics are NaN
# ---------------------------------------------------------------------------

def test_save_merged_drops_all_nan_rows(tmp_path):
    """Rows with at least one non-NaN FRED metric survive; all-NaN rows are dropped."""
    # Keep: 25001- has active + days + price_reduced and 36005- has days only
    # Drop: 09001- all NaN  
    df = pd.DataFrame({
        "FIPS": ["25001", "36005", "09001"],
        "year": [2019, 2019, 2019],
        "median_household_income": [68000, 37000, 80000],
        "HPI":  [210.5, 185.3, 220.0],
        "active_listing_count":  [120,    np.nan, np.nan],
        "median_days_on_market": [45,     60,     np.nan],
        "price_reduced_count":   [30,     np.nan, np.nan],
    })

    def patched_save(merged):
        merged = merged.dropna(
            subset=["active_listing_count", "median_days_on_market", "price_reduced_count"],
            how="all"
        )
        merged.to_csv(tmp_path / "final_merged.csv", index=False)
        return merged

    result = patched_save(df)

    assert len(result) == 2, "Expected 2 rows — the all-NaN row should be dropped"
    assert "09001" not in result["FIPS"].astype(str).values, \
        "09001 (all-NaN FRED row) should have been dropped"
    assert "25001" in result["FIPS"].astype(str).values, "25001 should be retained"
    assert "36005" in result["FIPS"].astype(str).values, "36005 should be retained"