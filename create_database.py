import pandas as pd
import sqlite3
from pathlib import Path

# Paths
BASE = Path(".")
DATA = BASE / "data" / "processed"

DB_PATH = BASE / "bluestock_mf.db"
SCHEMA_PATH = BASE / "schema.sql"

# Connect to SQLite
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

# Execute schema
with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
    conn.executescript(file.read())

print("Star schema created successfully!")

# Load cleaned datasets
files = {
    "fund": "01_fund_master_cleaned.csv",
    "nav": "02_nav_history_cleaned.csv",
    "aum": "03_aum_by_fund_house_cleaned.csv",
    "sip": "04_monthly_sip_inflows_cleaned.csv",
    "category": "05_category_inflows_cleaned.csv",
    "folio": "06_industry_folio_count_cleaned.csv",
    "performance": "07_scheme_performance_cleaned.csv",
    "transactions": "08_investor_transactions_cleaned.csv",
    "holdings": "09_portfolio_holdings_cleaned.csv",
    "benchmark": "10_benchmark_indices_cleaned.csv"
}

df = {}

for key, filename in files.items():
    df[key] = pd.read_csv(DATA / filename)

# Prepare date dimension
date_values = set()

for key, col in [
    ("nav", "date"),
    ("aum", "date"),
    ("transactions", "transaction_date"),
    ("benchmark", "date"),
    ("holdings", "portfolio_date")
]:
    dates = pd.to_datetime(df[key][col], errors="coerce")
    date_values.update(dates.dropna().dt.strftime("%Y-%m-%d"))

# Create date dimension
date_dim = pd.DataFrame({"date_key": sorted(date_values)})

date_dim["year"] = pd.to_datetime(date_dim["date_key"]).dt.year
date_dim["month"] = pd.to_datetime(date_dim["date_key"]).dt.month
date_dim["day"] = pd.to_datetime(date_dim["date_key"]).dt.day
date_dim["quarter"] = pd.to_datetime(
    date_dim["date_key"]
).dt.quarter

date_dim.to_sql(
    "dim_date", conn, if_exists="append", index=False
)

print("Date dimension loaded:", len(date_dim))

# Load fund dimension
fund_columns = [
    "amfi_code", "fund_house", "scheme_name",
    "category", "sub_category", "plan",
    "launch_date", "benchmark", "expense_ratio_pct",
    "exit_load_pct", "min_sip_amount",
    "min_lumpsum_amount", "fund_manager",
    "risk_category", "sebi_category_code"
]

df["fund"][fund_columns].to_sql(
    "dim_fund", conn, if_exists="append", index=False
)

print("Fund dimension loaded:", len(df["fund"]))

# NAV fact
nav = df["nav"].copy()
nav["date_key"] = pd.to_datetime(
    nav["date"], errors="coerce"
).dt.strftime("%Y-%m-%d")

nav[["amfi_code", "date_key", "nav"]].to_sql(
    "fact_nav", conn, if_exists="append", index=False
)

print("NAV fact loaded:", len(nav))

# Transaction fact
transactions = df["transactions"].copy()

transactions["date_key"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
).dt.strftime("%Y-%m-%d")

transactions["investor_id"] = (
    transactions["investor_id"].astype(str)
)

transaction_columns = [
    "investor_id", "amfi_code", "date_key",
    "transaction_type", "amount_inr", "state",
    "city", "city_tier", "age_group", "gender",
    "annual_income_lakh", "payment_mode", "kyc_status"
]

transactions[transaction_columns].to_sql(
    "fact_transactions", conn, if_exists="append", index=False
)

print("Transaction fact loaded:", len(transactions))

# Performance fact
performance_columns = [
    "amfi_code", "return_1yr_pct", "return_3yr_pct",
    "return_5yr_pct", "benchmark_3yr_pct", "alpha",
    "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct",
    "aum_crore", "expense_ratio_pct",
    "morningstar_rating", "risk_grade"
]

df["performance"][performance_columns].to_sql(
    "fact_performance", conn, if_exists="append", index=False
)

print("Performance fact loaded:", len(df["performance"]))

# AUM fact
aum = df["aum"].copy()

aum["date_key"] = pd.to_datetime(
    aum["date"], errors="coerce"
).dt.strftime("%Y-%m-%d")

aum_columns = [
    "date_key", "fund_house", "aum_lakh_crore",
    "aum_crore", "num_schemes"
]

aum[aum_columns].to_sql(
    "fact_aum", conn, if_exists="append", index=False
)

print("AUM fact loaded:", len(aum))

# Load remaining four datasets as separate tables
extra_tables = {
    "04_monthly_sip_inflows": "sip",
    "05_category_inflows": "category",
    "06_industry_folio_count": "folio",
    "09_portfolio_holdings": "holdings",
    "10_benchmark_indices": "benchmark"
}

for table, key in extra_tables.items():
    df[key].to_sql(
        table, conn, if_exists="replace", index=False
    )
    print(table, "loaded:", len(df[key]))

# Verify row counts
print("\nDATABASE ROW COUNT VERIFICATION")

tables = [
    "dim_fund",
    "dim_date",
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum",
    "04_monthly_sip_inflows",
    "05_category_inflows",
    "06_industry_folio_count",
    "09_portfolio_holdings",
    "10_benchmark_indices"
]

for table in tables:
    count = conn.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()[0]

    print(f"{table}: {count} rows")

conn.close()

print("\nDATABASE CREATED SUCCESSFULLY!")
print("Database:", DB_PATH)