import pandas as pd
from fredapi import Fred
import time

fred = Fred(api_key='90915560e48e2c71b778d15cbaa9d5c2')

ma_counties = {
    '25025': 'Suffolk',
    '25017': 'Middlesex',
    '25021': 'Norfolk',
    '25009': 'Essex',
    '25027': 'Worcester',
    '25013': 'Hampden',
    '25023': 'Plymouth',
    '25005': 'Bristol',
    '25015': 'Hampshire',
    '25001': 'Barnstable',
    '25003': 'Berkshire',
    '25011': 'Franklin',
    '25007': 'Dukes',
    '25019': 'Nantucket'
}

series_types = {
    'active_listing_count': 'ACTLISCOU',
    'median_days_on_market': 'MEDOYYDACOUNTY',
    'price_reduced_count': 'PRIREDCOU'
}

records = []

for fips, county_name in ma_counties.items():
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
df_fred.to_csv('fred_housing_metrics_ma.csv', index=False)
print("Saved fred_housing_metrics_ma.csv")
