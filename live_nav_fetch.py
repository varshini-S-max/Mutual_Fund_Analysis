import requests
import pandas as pd
from pathlib import Path

# Project folders
output_folder = Path("data/raw")
output_folder.mkdir(parents=True, exist_ok=True)

# Six mutual fund schemes
schemes = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

all_nav_data = []

for code, name in schemes.items():

    url = f"https://api.mfapi.in/mf/{code}"

    print(f"\nFetching NAV: {name} ({code})")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()
        nav_data = result.get("data", [])

        if not nav_data:
            print("No NAV data available.")
            continue

        df = pd.DataFrame(nav_data)

        df["scheme_code"] = code
        df["scheme_name"] = name

        all_nav_data.append(df)

        print("NAV records fetched:", len(df))
        print("Latest NAV:", df.iloc[0]["nav"])
        print("Latest Date:", df.iloc[0]["date"])

    except Exception as e:
        print("Error:", e)

# Save combined NAV data
if all_nav_data:
    final_df = pd.concat(all_nav_data, ignore_index=True)

    output_file = output_folder / "live_nav_all_schemes.csv"
    final_df.to_csv(output_file, index=False)

    print("\nAll available NAV data saved successfully!")
    print("File:", output_file)
else:
    print("\nNo NAV data could be fetched.")