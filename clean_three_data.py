import pandas as pd
from pathlib import Path

# Folder paths
RAW = Path("data/raw")
PROCESSED = Path("data/processed")

PROCESSED.mkdir(parents=True, exist_ok=True)

# Dataset details
datasets = {
    "02_nav_history": "02_nav_history.csv",
    "07_scheme_performance": "07_scheme_performance.csv",
    "08_investor_transactions": "08_investor_transactions.csv"
}

for name, filename in datasets.items():

    print(f"\nProcessing {filename}...")

    # Find original CSV file
    matches = list(RAW.glob(f"*-{filename}"))

    if not matches:
        matches = list(RAW.glob(filename))

    if not matches:
        print(f"ERROR: {filename} not found!")
        continue

    # Load dataset
    df = pd.read_csv(matches[0])

    # Remove extra spaces in column names
    df.columns = df.columns.str.strip()

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Convert date columns
    for col in df.columns:
        if "date" in col.lower():
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # NAV HISTORY CLEANING
    if name == "02_nav_history":

        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

        df = df.sort_values(["amfi_code", "date"])

        # Forward fill missing NAV values within each scheme
        df["nav"] = df.groupby("amfi_code")["nav"].ffill()

        # Remove invalid NAV values
        df = df[df["nav"] > 0]

    # SCHEME PERFORMANCE CLEANING
    elif name == "07_scheme_performance":

        # Convert return and performance columns to numeric
        for col in df.columns:
            if any(word in col.lower() for word in [
                "return", "alpha", "beta", "sharpe",
                "sortino", "expense", "aum", "rating",
                "drawdown", "volatility", "stddev"
            ]):
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Flag unusual expense ratios
        if "expense_ratio_pct" in df.columns:
            df["expense_ratio_flag"] = (
                (df["expense_ratio_pct"] < 0.1) |
                (df["expense_ratio_pct"] > 2.5)
            )

    # INVESTOR TRANSACTIONS CLEANING
    elif name == "08_investor_transactions":

        # Convert transaction amount
        df["amount_inr"] = pd.to_numeric(
            df["amount_inr"], errors="coerce"
        )

        # Remove invalid transaction amounts
        df = df[df["amount_inr"] > 0]

        # Standardize transaction types
        df["transaction_type"] = (
            df["transaction_type"]
            .astype(str)
            .str.strip()
            .str.title()
        )

        # Standardize KYC status
        df["kyc_status"] = (
            df["kyc_status"]
            .astype(str)
            .str.strip()
            .str.title()
        )

    # Save cleaned dataset
    output_file = PROCESSED / f"{name}_cleaned.csv"

    df.to_csv(output_file, index=False)

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Saved:", output_file)

print("\n================================")
print("ALL THREE DATASETS PROCESSED!")
print("================================")