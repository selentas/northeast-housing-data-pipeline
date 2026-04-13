import pandas as pd
rucc = pd.read_csv("Ruralurbancontinuumcodes2023.csv", encoding="latin-1")
rucc = rucc[rucc["Attribute"] == "RUCC_2023"]
ct_rucc = rucc[rucc["FIPS"].astype(str).str.zfill(5).str.startswith("09")]
print(ct_rucc[["FIPS"]].drop_duplicates())