"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: acquire.py (1 of 2 files in data layer)
Fetches raw housing data from three sources (FRED, Census ACS, and FHFA) and saves each to CSV.
""" 

# import needed libraries
import pandas as pd
import requests
from fredapi import Fred
import time

# api keys
FRED_API_KEY = '90915560e48e2c71b778d15cbaa9d5c2'
CENSUS_API_KEY = "08b42459c68f6fc5ff9b4a44c297be3798b8efb2"

# fips codes for all counties in the Northeast region
NORTHEAST_COUNTIES = {
    # Massachusetts
    '25025': 'Suffolk, MA', '25017': 'Middlesex, MA', '25021': 'Norfolk, MA',
    '25009': 'Essex, MA', '25027': 'Worcester, MA', '25013': 'Hampden, MA',
    '25023': 'Plymouth, MA', '25005': 'Bristol, MA', '25015': 'Hampshire, MA',
    '25001': 'Barnstable, MA', '25003': 'Berkshire, MA', '25011': 'Franklin, MA',
    '25007': 'Dukes, MA', '25019': 'Nantucket, MA',
    # Connecticut
    '9001': 'Fairfield, CT', '9003': 'Hartford, CT', '9005': 'Litchfield, CT',
    '9007': 'Middlesex, CT', '9009': 'New Haven, CT', '9011': 'New London, CT',
    '9013': 'Tolland, CT', '9015': 'Windham, CT',
    # Rhode Island
    '44001': 'Bristol, RI', '44003': 'Kent, RI', '44005': 'Newport, RI',
    '44007': 'Providence, RI', '44009': 'Washington, RI',
    # Vermont
    '50001': 'Addison, VT', '50003': 'Bennington, VT', '50005': 'Caledonia, VT',
    '50007': 'Chittenden, VT', '50009': 'Essex, VT', '50011': 'Franklin, VT',
    '50013': 'Grand Isle, VT', '50015': 'Lamoille, VT', '50017': 'Orange, VT',
    '50019': 'Orleans, VT', '50021': 'Rutland, VT', '50023': 'Washington, VT',
    '50025': 'Windham, VT', '50027': 'Windsor, VT',
    # New Hampshire
    '33001': 'Belknap, NH', '33003': 'Carroll, NH', '33005': 'Cheshire, NH',
    '33007': 'Coos, NH', '33009': 'Grafton, NH', '33011': 'Hillsborough, NH',
    '33013': 'Merrimack, NH', '33015': 'Rockingham, NH', '33017': 'Strafford, NH',
    '33019': 'Sullivan, NH',
    # Maine
    '23001': 'Androscoggin, ME', '23003': 'Aroostook, ME', '23005': 'Cumberland, ME',
    '23007': 'Franklin, ME', '23009': 'Hancock, ME', '23011': 'Kennebec, ME',
    '23013': 'Knox, ME', '23015': 'Lincoln, ME', '23017': 'Oxford, ME',
    '23019': 'Penobscot, ME', '23021': 'Piscataquis, ME', '23023': 'Sagadahoc, ME',
    '23025': 'Somerset, ME', '23027': 'Waldo, ME', '23029': 'Washington, ME',
    '23031': 'York, ME',
    # New York
    '36001': 'Albany, NY', '36003': 'Allegany, NY', '36005': 'Bronx, NY',
    '36007': 'Broome, NY', '36009': 'Cattaraugus, NY', '36011': 'Cayuga, NY',
    '36013': 'Chautauqua, NY', '36015': 'Chemung, NY', '36017': 'Chenango, NY',
    '36019': 'Clinton, NY', '36021': 'Columbia, NY', '36023': 'Cortland, NY',
    '36025': 'Delaware, NY', '36027': 'Dutchess, NY', '36029': 'Erie, NY',
    '36031': 'Essex, NY', '36033': 'Franklin, NY', '36035': 'Fulton, NY',
    '36037': 'Genesee, NY', '36039': 'Greene, NY', '36041': 'Hamilton, NY',
    '36043': 'Herkimer, NY', '36045': 'Jefferson, NY', '36047': 'Kings, NY',
    '36049': 'Lewis, NY', '36051': 'Livingston, NY', '36053': 'Madison, NY',
    '36055': 'Monroe, NY', '36057': 'Montgomery, NY', '36059': 'Nassau, NY',
    '36061': 'New York, NY', '36063': 'Niagara, NY', '36065': 'Oneida, NY',
    '36067': 'Onondaga, NY', '36069': 'Ontario, NY', '36071': 'Orange, NY',
    '36073': 'Orleans, NY', '36075': 'Oswego, NY', '36077': 'Otsego, NY',
    '36079': 'Putnam, NY', '36081': 'Queens, NY', '36083': 'Rensselaer, NY',
    '36085': 'Richmond, NY', '36087': 'Rockland, NY', '36089': 'St. Lawrence, NY',
    '36091': 'Saratoga, NY', '36093': 'Schenectady, NY', '36095': 'Schoharie, NY',
    '36097': 'Schuyler, NY', '36099': 'Seneca, NY', '36101': 'Steuben, NY',
    '36103': 'Suffolk, NY', '36105': 'Sullivan, NY', '36107': 'Tioga, NY',
    '36109': 'Tompkins, NY', '36111': 'Ulster, NY', '36113': 'Warren, NY',
    '36115': 'Washington, NY', '36117': 'Wayne, NY', '36119': 'Westchester, NY',
    '36121': 'Wyoming, NY', '36123': 'Yates, NY',
    # New Jersey
    '34001': 'Atlantic, NJ', '34003': 'Bergen, NJ', '34005': 'Burlington, NJ',
    '34007': 'Camden, NJ', '34009': 'Cape May, NJ', '34011': 'Cumberland, NJ',
    '34013': 'Essex, NJ', '34015': 'Gloucester, NJ', '34017': 'Hudson, NJ',
    '34019': 'Hunterdon, NJ', '34021': 'Mercer, NJ', '34023': 'Middlesex, NJ',
    '34025': 'Monmouth, NJ', '34027': 'Morris, NJ', '34029': 'Ocean, NJ',
    '34031': 'Passaic, NJ', '34033': 'Salem, NJ', '34035': 'Somerset, NJ',
    '34037': 'Sussex, NJ', '34039': 'Union, NJ', '34041': 'Warren, NJ',
    # Pennsylvania
    '42001': 'Adams, PA', '42003': 'Allegheny, PA', '42005': 'Armstrong, PA',
    '42007': 'Beaver, PA', '42009': 'Bedford, PA', '42011': 'Berks, PA',
    '42013': 'Blair, PA', '42015': 'Bradford, PA', '42017': 'Bucks, PA',
    '42019': 'Butler, PA', '42021': 'Cambria, PA', '42023': 'Cameron, PA',
    '42025': 'Carbon, PA', '42027': 'Centre, PA', '42029': 'Chester, PA',
    '42031': 'Clarion, PA', '42033': 'Clearfield, PA', '42035': 'Clinton, PA',
    '42037': 'Columbia, PA', '42039': 'Crawford, PA', '42041': 'Cumberland, PA',
    '42043': 'Dauphin, PA', '42045': 'Delaware, PA', '42047': 'Elk, PA',
    '42049': 'Erie, PA', '42051': 'Fayette, PA', '42053': 'Forest, PA',
    '42055': 'Franklin, PA', '42057': 'Fulton, PA', '42059': 'Greene, PA',
    '42061': 'Huntingdon, PA', '42063': 'Indiana, PA', '42065': 'Jefferson, PA',
    '42067': 'Juniata, PA', '42069': 'Lackawanna, PA', '42071': 'Lancaster, PA',
    '42073':'Lawrence, PA', '42075': 'Lebanon, PA', '42077': 'Lehigh, PA',
    '42079': 'Luzerne, PA', '42081': 'Lycoming, PA', '42083': 'McKean, PA',
    '42085': 'Mercer, PA', '42087': 'Mifflin, PA', '42089': 'Monroe, PA',
    '42091': 'Montgomery, PA', '42093': 'Montour, PA', '42095': 'Northampton, PA',
    '42097': 'Northumberland, PA', '42099': 'Perry, PA', '42101': 'Philadelphia, PA',
    '42103': 'Pike, PA', '42105': 'Potter, PA', '42107': 'Schuylkill, PA',
    '42109': 'Snyder, PA', '42111': 'Somerset, PA', '42113': 'Sullivan, PA',
    '42115': 'Susquehanna, PA', '42117': 'Tioga, PA', '42119': 'Union, PA',
    '42121': 'Venango, PA', '42123': 'Warren, PA', '42125': 'Washington, PA',
    '42127': 'Wayne, PA', '42129': 'Westmoreland, PA', '42131': 'Wyoming, PA',
    '42133': 'York, PA',
    # Maryland
    '24001': 'Allegany, MD', '24003': 'Anne Arundel, MD', '24005': 'Baltimore, MD',
    '24510': 'Baltimore City, MD', '24009': 'Calvert, MD', '24011': 'Caroline, MD',
    '24013': 'Carroll, MD', '24015': 'Cecil, MD', '24017': 'Charles, MD',
    '24019': 'Dorchester, MD', '24021': 'Frederick, MD', '24023': 'Garrett, MD',
    '24025': 'Harford, MD', '24027': 'Howard, MD', '24029': 'Kent, MD',
    '24031': 'Montgomery, MD', '24033': 'Prince Georges, MD', '24035': 'Queen Annes, MD',
    '24037': 'St. Marys, MD', '24039': 'Somerset, MD', '24041': 'Talbot, MD',
    '24043': 'Washington, MD', '24045': 'Wicomico, MD', '24047': 'Worcester, MD',
    # Delaware
    '10001': 'Kent, DE', '10003': 'New Castle, DE', '10005': 'Sussex, DE',
}

# FRED series IDs for each metric
SERIES_TYPES = {
    'active_listing_count': 'ACTLISCOU',
    'median_days_on_market': 'MEDOYYDACOUNTY',
    'price_reduced_count': 'PRIREDCOU',
}

# years of interest
YEARS = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]


def fetch_fred():
    """
    Pull active listing count, median days on market, and price reduced count
    from FRED for all Northeast counties and save to fred_housing_metrics_northeast.csv.

    :param: none
    :return: none (saves CSV file)
    """
    fred = Fred(api_key=FRED_API_KEY)

    # store all records
    records = []
    total = len(NORTHEAST_COUNTIES) * len(SERIES_TYPES)
    count = 0

    # loop through counties and metrics
    for fips, county_name in NORTHEAST_COUNTIES.items():
        for metric, prefix in SERIES_TYPES.items():
            count += 1

            # build series ID (prefix + FIPS)
            series_id = f'{prefix}{fips}'
            try:

                # fetch time series data starting in 2015
                series = fred.get_series(series_id, observation_start='2015-01-01')

                # convert to row format
                for date, value in series.items():
                    records.append({
                        'FIPS': str(fips).zfill(5),  # pad here
                        'county': county_name,
                        'state': county_name.split(', ')[1],
                        'date': date,
                        'metric': metric,
                        'value': value
                    })
                print(f"  [{count}/{total}] Got {metric} for {county_name}")
            except:
                print(f"  [{count}/{total}] No data: {metric} for {county_name}")

            # avoid hitting API rate limits
            time.sleep(0.3)

    # create DataFrame and save
    df_fred = pd.DataFrame(records)
    df_fred.to_csv('fred_housing_metrics_northeast.csv', index=False)
    print(f"\nSaved fred_housing_metrics_northeast.csv — {len(df_fred)} rows across {df_fred['county'].nunique()} counties\n")


def fetch_census():
    """
    Pull ACS 5-year estimates (population, median income, housing units, vacancy)
    for all US counties across YEARS and save to census.csv.

    :param: none
    :return: none (saves CSV file)
    """
    # store data from all years
    all_years = []

    # loop through each year in YEARS
    for year in YEARS:
        url = f"https://api.census.gov/data/{year}/acs/acs5"

        # parameters for API request (population, income, housing, vacancy)
        params = {
            "get": "NAME,B01003_001E,B19013_001E,B25001_001E,B25002_003E",
            "for": "county:*",
            "in": "state:*",
            "key": CENSUS_API_KEY
        }

        # send request to Census API
        response = requests.get(url, params = params)

        # convert json response to df
        data = response.json()
        columns = data[0]
        rows = data[1:]
        df = pd.DataFrame(rows, columns = columns)

        # create fips code and add year column
        df["FIPS"] = df["state"] + df["county"]
        df["year"] = year

        # append to list
        all_years.append(df)
        print(f"Pulled {year} from census API: {len(df)} rows")

    # combine all years into one df, save to csv
    df_all = pd.concat(all_years, ignore_index = True)
    df_all.to_csv("census.csv", index = False)
    print("Saved census.csv")


def fetch_fhfa():
    """
    Filter the raw FHFA county-level House Price Index file to Northeast states and save to fhfa.csv.
    Connecticut is reported by planning region rather than county, so planning region rows are
    remapped to their corresponding county names and FIPS codes. Capitol region (09110) is dropped
    as it has been split; Hartford (09003) and Tolland (09013) are excluded along with it.
    Where two regions map to the same county (Fairfield, New Haven), HPI is averaged.
 
    :param: none
    :return: none (saves CSV file)
    """
 
    # mapping from CT planning region FIPS to (county name, county FIPS code)
    # Capitol (09110) is omitted, dropping Hartford and Tolland
    CT_REGION_TO_COUNTY = {
        "09120": ("Fairfield",  "09001"),   # Greater Bridgeport -> Fairfield (shared with Western)
        "09130": ("Middlesex",  "09007"),   # Lower CT River Valley -> Middlesex
        "09140": ("New Haven",  "09009"),   # Naugatuck Valley -> New Haven (shared with South Central)
        "09150": ("Windham",    "09015"),   # Northeastern CT -> Windham
        "09160": ("Litchfield", "09005"),   # NW Hills -> Litchfield
        "09170": ("New Haven",  "09009"),   # South Central CT -> New Haven (shared with Naugatuck)
        "09180": ("New London", "09011"),   # Southeastern CT -> New London
        "09190": ("Fairfield",  "09001"),   # Western CT -> Fairfield (shared with Greater Bridgeport)
    }
 
    # load raw fhfa data (skip header rows)
    df = pd.read_csv("hpi_at_county.csv", skiprows=5)
 
    # create padded FIPS column from original FIPS code column
    df["FIPS"] = df["FIPS code"].astype(str).str.zfill(5)
 
    # filter for Northeast states by their FIPS codes
    # New England states: Maine, New Hampshire, Vermont, Massachusetts, Rhode Island, Connecticut,
    #  New York, New Jersey, Pennsylvania, Maryland, and Deleware
    df = df[df["FIPS"].str.startswith(("23", "25", "50", "09", "44", "33", "34", "36", "42", "24", "10"))]
 
    # split CT planning region rows from all other rows
    ct_mask = df["FIPS"].isin(CT_REGION_TO_COUNTY)
    ct = df[ct_mask].copy()
    non_ct = df[~df["FIPS"].str.startswith("09")]
 
    # remap County name, FIPS code, and FIPS to county-level values
    ct["County"]    = ct["FIPS"].map({k: v[0] for k, v in CT_REGION_TO_COUNTY.items()})
    ct["FIPS code"] = ct["FIPS"].map({k: v[1] for k, v in CT_REGION_TO_COUNTY.items()})
    ct["FIPS"]      = ct["FIPS code"]
 
    # where two regions map to the same county (New Haven, Fairfield), average HPI columns
    hpi_cols = ["Annual Change (%)", "HPI", "HPI with 1990 base", "HPI with 2000 base"]
    ct = ct.groupby(["State", "County", "FIPS code", "FIPS", "Year"], as_index=False)[hpi_cols].mean()
 
    # combine back with non-CT data and save
    df = pd.concat([non_ct, ct], ignore_index=True)
 
    # preserve leading zeros on FIPS columns (e.g. Connecticut = 09xxx)
    df["FIPS"] = df["FIPS"].astype(str).str.zfill(5)
    df["FIPS code"] = df["FIPS code"].astype(str).str.zfill(5)
 
    df.to_csv("fhfa.csv", index=False)
    print("Saved fhfa.csv")
 

def main():
    fetch_fred()
    fetch_census()
    fetch_fhfa()

if __name__ == "__main__":
    main()