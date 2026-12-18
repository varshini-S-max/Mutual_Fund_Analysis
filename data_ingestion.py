import pandas as pd
import os

data_folder = "data/raw"

csv_files = [
    file for file in os.listdir(data_folder)
    if file.endswith(".csv")
]

print("Total CSV Datasets:", len(csv_files))

summary = []

for file in csv_files:

    file_path = os.path.join(data_folder, file)

    print("\n===================================")
    print("Dataset Name:", file)
    print("===================================")

    df = pd.read_csv(file_path)

    print("\nShape:", df.shape)

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 5 Rows:")
    print(df.head())

    missing = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()

    print("\nTotal Missing Values:", missing)
    print("Total Duplicate Rows:", duplicates)

    summary.append({
        "Dataset": file,
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Missing_Values": missing,
        "Duplicates": duplicates
    })

# Create summary DataFrame
summary_df = pd.DataFrame(summary)

# Save summary report
summary_df.to_csv(
    "data/processed/data_quality_summary.csv",
    index=False
)

print("\n===================================")
print("DATA QUALITY SUMMARY")
print("===================================")

print(summary_df)

print("\nAll datasets loaded successfully!")
print("Summary report saved successfully!")