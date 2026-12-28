import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


REQUIRED_COLUMNS = [
    "FlightDate",
    "Reporting_Airline",
    "Flight_Number_Reporting_Airline",
    "Origin",
    "Dest",
    "CRSDepTime",
    "DepDelay",
    "ArrDelay",
    "Cancelled",
    "Diverted",
    "Distance"
]

def validate_file(file_path):

    print(f"\nValidating {file_path.name}")

    df = pd.read_csv(
        file_path,
        usecols=REQUIRED_COLUMNS,
        low_memory=False
    )

    row_count = len(df)

    missing_values = df.isna().sum()

    duplicates = df.duplicated(
        subset=[
            "FlightDate",
            "Reporting_Airline",
            "Flight_Number_Reporting_Airline",
            "Origin",
            "Dest",
            "CRSDepTime"
        ]
    ).sum()

    print(f"Rows: {row_count:,}")
    print(f"Potential duplicates: {duplicates:,}")
    print("Missing values:")
    print(missing_values[missing_values > 0])

    cancelled = df["Cancelled"] == 1
    diverted = df["Diverted"] == 1
    completed = ~cancelled & ~diverted
    anomalies = df.loc[
        completed & df["ArrDelay"].isna()
    ]

    if not anomalies.empty:
        print("\n===== ANOMALY DETECTED =====")
        print(anomalies.to_string(index=False))

    quality_metrics = {
        "Cancelled flights": cancelled.sum(),
        "Diverted flights": diverted.sum(),
        "Completed flights": completed.sum(),
        "Completed missing departure delay":
            df.loc[completed, "DepDelay"].isna().sum(),
        "Completed missing arrival delay":
            df.loc[completed, "ArrDelay"].isna().sum()
    }

    return row_count, duplicates, missing_values, quality_metrics

def main():

    csv_files = sorted(RAW_DIR.glob("flights_*.csv"))

    total_rows = 0
    total_duplicates = 0

    total_missing = pd.Series(
        0, index=REQUIRED_COLUMNS, dtype="int64"
    )

    total_quality = {}

    for file_path in csv_files:

        rows, duplicates, missing, metrics = validate_file(file_path)

        total_rows += rows
        total_duplicates += duplicates
        total_missing += missing

        for key, value in metrics.items():
            total_quality[key] = total_quality.get(key, 0) + value

    print("\n===== VALIDATION SUMMARY =====")
    print(f"Files processed: {len(csv_files)}")
    print(f"Total records: {total_rows:,}")
    print(f"Potential duplicates: {total_duplicates:,}")

    print("\nTotal missing values:")
    print(total_missing)

    print("\n===== DATA QUALITY SUMMARY =====")

    for key, value in total_quality.items():
        print(f"{key}: {value:,}")


if __name__ == "__main__":
    main()