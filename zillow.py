import pandas as pd

url = "https://files.zillowstatic.com/research/public_csvs/zhvi/County_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"

df = pd.read_csv(url)

df.head(100).to_csv("zillow_sample.csv", index=False)

print("zillow_sample.csv saved")