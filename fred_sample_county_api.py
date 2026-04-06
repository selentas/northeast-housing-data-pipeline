import pandas as pd
from fredapi import Fred
import time

fred = Fred(api_key='90915560e48e2c71b778d15cbaa9d5c2')

df_census = pd.read_csv('census_sample.csv')

series_types = {
    'active_listing_count': 'ACTLISCOU',
    'median_days_on_market': 'MEDOYYDACOUNTY',
    'price_reduced_count': 'PRIREDCOU'
}

records = []

for fips in df_census['FIPS']:
    for metric, prefix in series_types.items():
        series_id = f'{prefix}{fips}'
        try:
            series = fred.get_series(series_id, observation_start='2015-01-01')
            for date, value in series.items():
                records.append({
                    'FIPS': fips,
                    'date': date,
                    'metric': metric,
                    'value': value
                })
            print(f"Got {metric} for {fips}")
        except:
            print(f"No {metric} for {fips}")
        time.sleep(0.5)

df_fred = pd.DataFrame(records)
df_fred = df_fred.head(100)
df_fred.to_csv('fred_housing_metrics.csv', index=False)
print("Saved fred_housing_metrics.csv")
print(df_fred)