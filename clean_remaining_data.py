import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
PROCESSED = Path("data/processed")

PROCESSED.mkdir(parents=True, exist_ok=True)

files = {
    "01_fund_master": "01_fund_master.csv",
    "03_aum_by_fund_house": "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows": "04_monthly_sip_inflows.csv",
    "05_category_inflows": "05_category_inflows.csv",
    "06_industry_folio_count": "06_industry_folio_count.csv",
    "09_portfolio_holdings": "09_portfolio_holdings.csv",
    "10_benchmark_indices": "10_benchmark_indices.csv"
}

for dataset, filename in files.items():

    file_path = RAW / filename

    # Locate the original file even if it has a timestamp prefix
    matches = list(RAW.glob(f"*-{filename}"))

    if not matches:
        matches = list(RAW.glob(filename))

    if not matches:
        print(f"File not found: {filename}")
        continue

    df = pd.read_csv(matches[0])

    # Remove completely duplicated rows
    df = df.drop_duplicates()

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert date-like columns
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Save cleaned dataset
    output = PROCESSED / f"{dataset}_cleaned.csv"
    df.to_csv(output, index=False)

    print(f"\n{filename}")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Saved:", output)