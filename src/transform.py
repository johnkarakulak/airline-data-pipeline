import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

COLUMN_MAPPING = {
    "FlightDate": "flight_date",
    "Year": "year",
    "Month": "month",
    "DayOfWeek": "day_of_week",
    "Reporting_Airline": "airline",
    "Flight_Number_Reporting_Airline": "flight_number",
    "Tail_Number": "tail_number",
    "Origin": "origin",
    "OriginCityName": "origin_city",
    "OriginState": "origin_state",
    "Dest": "destination",
    "DestCityName": "destination_city",
    "DestState": "destination_state",
    "CRSDepTime": "scheduled_departure",
    "DepTime": "actual_departure",
    "DepDelay": "departure_delay",
    "CRSArrTime": "scheduled_arrival",
    "ArrTime": "actual_arrival",
    "ArrDelay": "arrival_delay",
    "Cancelled": "cancelled",
    "CancellationCode": "cancellation_code",
    "Diverted": "diverted",
    "Distance": "distance",
    "AirTime": "air_time",
    "TaxiIn": "taxi_in",
    "TaxiOut": "taxi_out",
    "CarrierDelay": "carrier_delay",
    "WeatherDelay": "weather_delay",
    "NASDelay": "nas_delay",
    "SecurityDelay": "security_delay",
    "LateAircraftDelay": "late_aircraft_delay"
}

def transform_file(file_path):

    print(f"\nProcessing {file_path.name}")

    string_columns = [
        "Reporting_Airline",
        "Flight_Number_Reporting_Airline",
        "Tail_Number",
        "Origin",
        "OriginCityName",
        "OriginState",
        "Dest",
        "DestCityName",
        "DestState",
        "CancellationCode"
    ]

    dtypes = {
        column: "string" if column in string_columns else "float64"
        for column in COLUMN_MAPPING
        if column != "FlightDate"
    }

    df = pd.read_csv(
        file_path,
        usecols=list(COLUMN_MAPPING.keys()),
        dtype=dtypes,
        low_memory=False
    )

    df = df.rename(columns=COLUMN_MAPPING)

    df["flight_date"] = pd.to_datetime(df["flight_date"])

    df["year"] = df["year"].astype("int16")
    df["month"] = df["month"].astype("int8")
    df["day_of_week"] = df["day_of_week"].astype("int8")
    df["cancelled"] = df["cancelled"].astype("int8")
    df["diverted"] = df["diverted"].astype("int8")

    df["flight_status"] = "Completed"

    df.loc[df["diverted"] == 1, "flight_status"] = "Diverted"
    df.loc[df["cancelled"] == 1, "flight_status"] = "Cancelled"

    df["route"] = df["origin"] + "-" + df["destination"]

    df["data_quality_flag"] = (
        (df["flight_status"] == "Completed") &
        (df["arrival_delay"].isna())
    )

    output_path = PROCESSED_DIR / f"{file_path.stem}.parquet"

    df.to_parquet(
        output_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    raw_size = file_path.stat().st_size
    processed_size = output_path.stat().st_size
    quality_flags = df["data_quality_flag"].sum()

    print(f"Rows: {len(df):,}")
    print(f"Quality flags: {quality_flags:,}")
    print(f"Parquet size: {processed_size / 1024**2:.2f} MB")

    return len(df), raw_size, processed_size, quality_flags


def main():

    csv_files = sorted(RAW_DIR.glob("flights_*.csv"))

    if not csv_files:
        raise FileNotFoundError("No flight CSV files found.")

    total_rows = 0
    total_raw_size = 0
    total_processed_size = 0
    total_flags = 0

    for file_path in csv_files:

        rows, raw_size, processed_size, flags = transform_file(file_path)

        total_rows += rows
        total_raw_size += raw_size
        total_processed_size += processed_size
        total_flags += flags

    reduction = (
        1 - total_processed_size / total_raw_size
    ) * 100

    print("\n===== TRANSFORMATION SUMMARY =====")
    print(f"Files processed: {len(csv_files)}")
    print(f"Total records: {total_rows:,}")
    print(f"Total quality flags: {total_flags:,}")
    print(f"Original CSV size: {total_raw_size / 1024**3:.2f} GB")
    print(f"Parquet size: {total_processed_size / 1024**2:.2f} MB")
    print(f"Storage reduction: {reduction:.2f}%")


if __name__ == "__main__":
    main()