import pandas as pd
from pathlib import Path

raw_folder = Path("data/raw")

fund_file = next(raw_folder.glob("*fund_master.csv"))

df = pd.read_csv(fund_file)

print("\nTOTAL FUNDS:", len(df))

print("\nUNIQUE FUND HOUSES:")
print(df["fund_house"].unique())

print("\nUNIQUE CATEGORIES:")
print(df["category"].unique())

print("\nUNIQUE SUB-CATEGORIES:")
print(df["sub_category"].unique())

print("\nUNIQUE RISK CATEGORIES:")
print(df["risk_category"].unique())

print("\nAMFI SCHEME CODES:")
print(df[["amfi_code", "scheme_name"]].head(10))