import requests
import pandas as pd
import io

ZHVI_URL = (
    "https://files.zillowstatic.com/research/public_csvs/zhvi/"
    "County_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"
)
INVENTORY_URL = (
    "https://files.zillowstatic.com/research/public_csvs/invt_fs/"
    "County_invt_fs_uc_sfrcondo_month.csv"
)

GEO_COLS = ["RegionID", "SizeRank", "RegionName", "RegionType",
            "StateName", "State", "Metro", "StateCodeFIPS", "MunicipalCodeFIPS"]


def fetch_zillow(url, value_name, start_year=2015):
    """
    Fetch a Zillow county-level CSV, build FIPS, and melt to long format.

    Args:
        url (str): Direct URL to the Zillow CSV file.
        value_name (str): Name for the value column (e.g. 'zhvi', 'inventory').
        start_year (int): Earliest year to include. Default is 2015.

    Returns:
        pd.DataFrame: Long-format DataFrame with columns:
            fips, RegionName, State, date, <value_name>
    """
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    df = pd.read_csv(io.StringIO(response.text))

    date_cols = [c for c in df.columns if c not in GEO_COLS]

    df["fips"] = (
        df["StateCodeFIPS"].astype(str).str.zfill(2)
        + df["MunicipalCodeFIPS"].astype(str).str.zfill(3)
    )

    df_long = df[["fips", "RegionName", "State"] + date_cols].melt(
        id_vars=["fips", "RegionName", "State"],
        value_vars=date_cols,
        var_name="date",
        value_name=value_name,
    )

    df_long["date"] = pd.to_datetime(df_long["date"])
    df_long = df_long[df_long["date"].dt.year >= start_year]

    return df_long.reset_index(drop=True)


if __name__ == "__main__":
    zhvi = fetch_zillow(ZHVI_URL, "zhvi")
    inventory = fetch_zillow(INVENTORY_URL, "inventory")

    zhvi.head(100).to_csv("zhvi_sample.csv", index=False)
    inventory.head(100).to_csv("inventory_sample.csv", index=False)
    print("Saved zhvi_sample.csv and inventory_sample.csv")