from pathlib import Path
import pyarrow.parquet as pq


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def main():

    files = sorted(PROCESSED_DIR.glob("flights_*.parquet"))

    if not files:
        raise FileNotFoundError("No Parquet files found.")

    total_rows = 0
    reference_schema = pq.read_schema(files[0])
    schema_errors = []

    for file in files:

        parquet_file = pq.ParquetFile(file)

        total_rows += parquet_file.metadata.num_rows

        if not parquet_file.schema_arrow.equals(reference_schema):
            schema_errors.append(file.name)

    print("\n===== PARQUET VERIFICATION =====")
    print(f"Files verified: {len(files)}")
    print(f"Total records: {total_rows:,}")
    print(f"Columns: {len(reference_schema)}")
    print(f"Schema mismatches: {len(schema_errors)}")

    if schema_errors:
        print("Mismatched files:", schema_errors)


if __name__ == "__main__":
    main()