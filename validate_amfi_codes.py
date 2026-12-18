import pandas as pd
from pathlib import Path

raw_folder = Path("data/raw")

# Find the two datasets
fund_file = next(raw_folder.glob("*fund_master.csv"))
nav_file = next(raw_folder.glob("*nav_history.csv"))

# Load datasets
fund_master = pd.read_csv(fund_file)
nav_history = pd.read_csv(nav_file)

# Extract unique AMFI codes
fund_codes = set(fund_master["amfi_code"].dropna().astype(int))
nav_codes = set(nav_history["amfi_code"].dropna().astype(int))

# Compare codes
missing_codes = fund_codes - nav_codes
extra_codes = nav_codes - fund_codes

print("AMFI CODE VALIDATION")
print("--------------------")
print("Unique Fund Master Codes:", len(fund_codes))
print("Unique NAV History Codes:", len(nav_codes))
print("Codes missing in NAV History:", len(missing_codes))
print("Extra codes in NAV History:", len(extra_codes))

if missing_codes:
    print("\nMissing AMFI Codes:", missing_codes)
else:
    print("\nSUCCESS: All Fund Master AMFI codes exist in NAV History!")