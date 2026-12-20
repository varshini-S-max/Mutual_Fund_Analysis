import pandas as pd
from pathlib import Path

folder = Path("data/processed")

for file in sorted(folder.glob("*_cleaned.csv")):

    df = pd.read_csv(file)

    print("\n" + "=" * 60)
    print("FILE:", file.name)
    print("ROWS:", len(df))
    print("COLUMNS:", df.columns.tolist())
    print("=" * 60)