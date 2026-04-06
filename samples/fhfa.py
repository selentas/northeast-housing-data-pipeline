import requests
import pandas as pd
import io

URL = "https://www.fhfa.gov/hpi/download/monthly/hpi_master.csv"

response = requests.get(URL, timeout=60)
response.raise_for_status()

df = pd.read_csv(io.StringIO(response.text))

df = df[df["level"] == "State"]
df["FIPS"] = df["place_id"].astype(str).str.zfill(2)

df_sample = df.head(100)
df_sample.to_csv("fhfa_sample.csv", index=False)
print("Saved fhfa_sample.csv")