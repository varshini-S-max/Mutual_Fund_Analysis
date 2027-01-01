
from pathlib import Path
from datetime import datetime
import pandas as pd
import requests
import time

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MASTER_FILE = BASE_DIR / "data" / "processed" / "01_fund_master_cleaned.csv"
OUTPUT_FILE = BASE_DIR / "data" / "raw" / "live_nav_all_schemes.csv"
LOG_FILE = BASE_DIR / "reports" / "etl_log.txt"

API_URL = "https://api.mfapi.in/mf/{}"


def log_message(message):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(f"{datetime.now()} - {message}\n")
    print(message)


def fetch_nav():
    log_message("Starting automated NAV ETL")

    if not MASTER_FILE.exists():
        raise FileNotFoundError(f"Fund master not found: {MASTER_FILE}")

    funds = pd.read_csv(MASTER_FILE)

    # Identify AMFI code column
    possible_columns = ["amfi_code", "scheme_code", "AMFI_Code"]
    code_column = next(
        (col for col in possible_columns if col in funds.columns),
        None
    )

    if code_column is None:
        raise ValueError(
            f"AMFI code column not found. Available columns: {list(funds.columns)}"
        )

    new_records = []

    for code in funds[code_column].dropna().unique():
        try:
            response = requests.get(
                API_URL.format(int(code)),
                timeout=30
            )
            response.raise_for_status()

            data = response.json().get("data", [])

            if not data:
                log_message(f"No NAV data for scheme {code}")
                continue

            # Fetch only the latest NAV record
            latest = data[0]

            new_records.append({
                "amfi_code": int(code),
                "date": latest["date"],
                "nav": float(latest["nav"])
            })

            log_message(f"Fetched scheme {code}")
            time.sleep(0.3)

        except Exception as error:
            log_message(f"FAILED scheme {code}: {error}")

    if not new_records:
        log_message("No new NAV records fetched")
        return

    new_df = pd.DataFrame(new_records)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    if OUTPUT_FILE.exists():
        old_df = pd.read_csv(OUTPUT_FILE)
        combined = pd.concat([old_df, new_df], ignore_index=True)
    else:
        combined = new_df

    combined["amfi_code"] = pd.to_numeric(
        combined["amfi_code"], errors="coerce"
    )
    combined["nav"] = pd.to_numeric(
        combined["nav"], errors="coerce"
    )

    combined = combined.drop_duplicates(
        subset=["amfi_code", "date"],
        keep="last"
    )

    combined.to_csv(OUTPUT_FILE, index=False)

    log_message(f"ETL completed. Total records: {len(combined)}")


if __name__ == "__main__":
    try:
        fetch_nav()
    except Exception as error:
        log_message(f"ETL FAILED: {error}")
        raise
