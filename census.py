import requests
import pandas as pd

API_KEY = "08b42459c68f6fc5ff9b4a44c297be3798b8efb2"

url = "https://api.census.gov/data/2022/acs/acs5"

params = {
    "get": "NAME,B01003_001E,B19013_001E,B25001_001E,B25002_003E",
    "for": "county:*",
    "in": "state:*",
    "key": API_KEY
}

response = requests.get(url, params=params)
data = response.json()

columns = data[0]
rows = data[1:]

df = pd.DataFrame(rows, columns=columns)

df["FIPS"] = df["state"] + df["county"]

df_sample = df.head(100)

df_sample.to_csv("census_sample.csv", index=False)

print("Saved census_sample.csv")