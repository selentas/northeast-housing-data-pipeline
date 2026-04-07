import pandas as pd
from fredapi import Fred
import time

fred = Fred(api_key='90915560e48e2c71b778d15cbaa9d5c2')

ne_counties = {
    # Massachusetts
    '25025': 'Suffolk, MA',
    '25017': 'Middlesex, MA',
    '25021': 'Norfolk, MA',
    '25009': 'Essex, MA',
    '25027': 'Worcester, MA',
    '25013': 'Hampden, MA',
    '25023': 'Plymouth, MA',
    '25005': 'Bristol, MA',
    '25015': 'Hampshire, MA',
    '25001': 'Barnstable, MA',
    '25003': 'Berkshire, MA',
    '25011': 'Franklin, MA',
    '25007': 'Dukes, MA',
    '25019': 'Nantucket, MA',
    # Connecticut
    '9001': 'Fairfield, CT',
    '9003': 'Hartford, CT',
    '9005': 'Litchfield, CT',
    '9007': 'Middlesex, CT',
    '9009': 'New Haven, CT',
    '9011': 'New London, CT',
    '9013': 'Tolland, CT',
    '9015': 'Windham, CT',
    # Rhode Island
    '44001': 'Bristol, RI',
    '44003': 'Kent, RI',
    '44005': 'Newport, RI',
    '44007': 'Providence, RI',
    '44009': 'Washington, RI',
    # Vermont
    '50001': 'Addison, VT',
    '50003': 'Bennington, VT',
    '50005': 'Caledonia, VT',
    '50007': 'Chittenden, VT',
    '50009': 'Essex, VT',
    '50011': 'Franklin, VT',
    '50013': 'Grand Isle, VT',
    '50015': 'Lamoille, VT',
    '50017': 'Orange, VT',
    '50019': 'Orleans, VT',
    '50021': 'Rutland, VT',
    '50023': 'Washington, VT',
    '50025': 'Windham, VT',
    '50027': 'Windsor, VT',
    # New Hampshire
    '33001': 'Belknap, NH',
    '33003': 'Carroll, NH',
    '33005': 'Cheshire, NH',
    '33007': 'Coos, NH',
    '33009': 'Grafton, NH',
    '33011': 'Hillsborough, NH',
    '33013': 'Merrimack, NH',
    '33015': 'Rockingham, NH',
    '33017': 'Strafford, NH',
    '33019': 'Sullivan, NH',
    # Maine
    '23001': 'Androscoggin, ME',
    '23003': 'Aroostook, ME',
    '23005': 'Cumberland, ME',
    '23007': 'Franklin, ME',
    '23009': 'Hancock, ME',
    '23011': 'Kennebec, ME',
    '23013': 'Knox, ME',
    '23015': 'Lincoln, ME',
    '23017': 'Oxford, ME',
    '23019': 'Penobscot, ME',
    '23021': 'Piscataquis, ME',
    '23023': 'Sagadahoc, ME',
    '23025': 'Somerset, ME',
    '23027': 'Waldo, ME',
    '23029': 'Washington, ME',
    '23031': 'York, ME',
}

series_types = {
    'active_listing_count': 'ACTLISCOU',
    'median_days_on_market': 'MEDOYYDACOUNTY',
    'price_reduced_count': 'PRIREDCOU'
}

records = []

for fips, county_name in ne_counties.items():
    for metric, prefix in series_types.items():
        series_id = f'{prefix}{fips}'
        try:
            series = fred.get_series(series_id, observation_start='2015-01-01')
            for date, value in series.items():
                records.append({
                    'FIPS': fips,
                    'county': county_name,
                    'date': date,
                    'metric': metric,
                    'value': value
                })
            print(f"Got {metric} for {county_name}")
        except:
            print(f"No {metric} for {county_name}")
        time.sleep(0.5)

df_fred = pd.DataFrame(records)
<<<<<<< Updated upstream
df_fred.to_csv('fred_housing_metrics_ma.csv', index=False)
print("Saved fred_housing_metrics_ma.csv")
=======
df_fred.to_csv('fred_housing_metrics_ne.csv', index=False)
print("Saved fred_housing_metrics_ma.csv")
>>>>>>> Stashed changes
