import requests
import pandas as pd

API_KEY = "08b42459c68f6fc5ff9b4a44c297be3798b8efb2"

YEARS = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]

all_years = []

for year in YEARS:
    url = f"https://api.census.gov/data/{year}/acs/acs5"
    params = {
        "get": "NAME,B01003_001E,B19013_001E,B25001_001E,B25002_003E",
        "for": "county:*",
        "in": "state:*",
        "key": API_KEY
    }
    response = requests.get(url, params = params)
    data = response.json()
    columns = data[0]
    rows = data[1:]
    df = pd.DataFrame(rows, columns = columns)
    df["FIPS"] = df["state"] + df["county"]
    df["year"] = year
    all_years.append(df)
    print(f"Pulled {year}")

df_all = pd.concat(all_years, ignore_index = True)
df_all.to_csv("census.csv", index = False)
print("Saved census.csv")