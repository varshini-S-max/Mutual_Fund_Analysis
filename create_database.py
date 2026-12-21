import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, event, text

# --------------------------------------------------
# 1. PATHS AND DATABASE CONNECTION
# --------------------------------------------------

BASE = Path(".")
DATA = BASE / "data" / "processed"

DB_PATH = BASE / "bluestock_mf.db"
SCHEMA_PATH = BASE / "schema.sql"

engine = create_engine(f"sqlite:///{DB_PATH}")

# Enable foreign key enforcement for every connection
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

print("SQLAlchemy database connection established!")

# --------------------------------------------------
# 2. EXECUTE STAR SCHEMA
# --------------------------------------------------

with engine.begin() as conn:

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()

    # Execute individual SQL statements
    statements = [
        statement.strip()
        for statement in schema.split(";")
        if statement.strip()
        and not statement.strip().upper().startswith("PRAGMA")
    ]

    for statement in statements:
        conn.execute(text(statement))

print("Star schema created successfully!")

# --------------------------------------------------
# 3. LOAD ALL 10 CLEANED DATASETS
# --------------------------------------------------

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

    file_path = DATA / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Missing dataset: {file_path}")

    df[key] = pd.read_csv(file_path)

    print(f"Loaded {filename}: {len(df[key])} rows")

# --------------------------------------------------
# 4. CLEAR OLD DATA BEFORE RELOADING
# --------------------------------------------------

# Prevent duplicate records when the script is rerun.
# Existing tables and schema are preserved.

tables_to_clear = [
    "fact_nav",
    "fact_transactions",
    "fact_performance",
    "fact_aum",
    "dim_fund",
    "dim_date"
]

with engine.begin() as conn:

    for table in tables_to_clear:
        conn.execute(text(f'DELETE FROM "{table}"'))

print("\nPrevious records cleared successfully!")

# --------------------------------------------------
# 5. PREPARE DATE DIMENSION
# --------------------------------------------------

date_values = set()

date_columns = [
    ("nav", "date"),
    ("aum", "date"),
    ("transactions", "transaction_date"),
    ("benchmark", "date"),
    ("holdings", "portfolio_date")
]

for key, col in date_columns:

    dates = pd.to_datetime(
        df[key][col],
        errors="coerce"
    )

    date_values.update(
        dates.dropna().dt.strftime("%Y-%m-%d")
    )

date_dim = pd.DataFrame({
    "date_key": sorted(date_values)
})

date_dim["year"] = pd.to_datetime(
    date_dim["date_key"]
).dt.year

date_dim["month"] = pd.to_datetime(
    date_dim["date_key"]
).dt.month

date_dim["day"] = pd.to_datetime(
    date_dim["date_key"]
).dt.day

date_dim["quarter"] = pd.to_datetime(
    date_dim["date_key"]
).dt.quarter

date_dim.to_sql(
    "dim_date",
    engine,
    if_exists="append",
    index=False
)

print("Date dimension loaded:", len(date_dim))

# --------------------------------------------------
# 6. LOAD FUND DIMENSION
# --------------------------------------------------

fund_columns = [
    "amfi_code", "fund_house", "scheme_name",
    "category", "sub_category", "plan",
    "launch_date", "benchmark", "expense_ratio_pct",
    "exit_load_pct", "min_sip_amount",
    "min_lumpsum_amount", "fund_manager",
    "risk_category", "sebi_category_code"
]

df["fund"][fund_columns].to_sql(
    "dim_fund",
    engine,
    if_exists="append",
    index=False
)

print("Fund dimension loaded:", len(df["fund"]))

# --------------------------------------------------
# 7. LOAD NAV FACT TABLE
# --------------------------------------------------

nav = df["nav"].copy()

nav["date_key"] = pd.to_datetime(
    nav["date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")

nav = nav.dropna(subset=["date_key"])

nav_columns = [
    "amfi_code", "date_key", "nav"
]

nav[nav_columns].to_sql(
    "fact_nav",
    engine,
    if_exists="append",
    index=False
)

print("NAV fact loaded:", len(nav))

# --------------------------------------------------
# 8. LOAD TRANSACTION FACT TABLE
# --------------------------------------------------

transactions = df["transactions"].copy()

transactions["date_key"] = pd.to_datetime(
    transactions["transaction_date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")

transactions = transactions.dropna(
    subset=["date_key", "amfi_code"]
)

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
    "fact_transactions",
    engine,
    if_exists="append",
    index=False
)

print("Transaction fact loaded:", len(transactions))

# --------------------------------------------------
# 9. LOAD PERFORMANCE FACT TABLE
# --------------------------------------------------

performance_columns = [
    "amfi_code", "return_1yr_pct", "return_3yr_pct",
    "return_5yr_pct", "benchmark_3yr_pct", "alpha",
    "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct",
    "aum_crore", "expense_ratio_pct",
    "morningstar_rating", "risk_grade"
]

df["performance"][performance_columns].to_sql(
    "fact_performance",
    engine,
    if_exists="append",
    index=False
)

print("Performance fact loaded:", len(df["performance"]))

# --------------------------------------------------
# 10. LOAD AUM FACT TABLE
# --------------------------------------------------

aum = df["aum"].copy()

aum["date_key"] = pd.to_datetime(
    aum["date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")

aum = aum.dropna(subset=["date_key"])

aum_columns = [
    "date_key", "fund_house", "aum_lakh_crore",
    "aum_crore", "num_schemes"
]

aum[aum_columns].to_sql(
    "fact_aum",
    engine,
    if_exists="append",
    index=False
)

print("AUM fact loaded:", len(aum))

# --------------------------------------------------
# 11. LOAD REMAINING FIVE DATASETS
# --------------------------------------------------

extra_tables = {
    "04_monthly_sip_inflows": "sip",
    "05_category_inflows": "category",
    "06_industry_folio_count": "folio",
    "09_portfolio_holdings": "holdings",
    "10_benchmark_indices": "benchmark"
}

for table, key in extra_tables.items():

    df[key].to_sql(
        table,
        engine,
        if_exists="replace",
        index=False
    )

    print(
        f"{table} loaded: {len(df[key])} rows"
    )

# --------------------------------------------------
# 12. VERIFY DATABASE ROW COUNTS
# --------------------------------------------------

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

print("\nDATABASE ROW COUNT VERIFICATION")

with engine.connect() as conn:

    for table in tables:

        count = conn.execute(
            text(f'SELECT COUNT(*) FROM "{table}"')
        ).scalar()

        print(f"{table}: {count} rows")

# --------------------------------------------------
# 13. CLOSE DATABASE CONNECTION
# --------------------------------------------------

engine.dispose()

print("\nDATABASE CREATED SUCCESSFULLY!")
print("Database:", DB_PATH)
print("SQLAlchemy create_engine() used successfully!")
print("Pandas df.to_sql() used successfully!")