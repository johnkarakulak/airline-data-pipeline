import os
from io import StringIO
from pathlib import Path

import psycopg2
import pyarrow.parquet as pq
from psycopg2 import sql
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

load_dotenv(BASE_DIR / ".env")


def get_connection():

    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=os.getenv("POSTGRES_PORT"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


def load_file(connection, file_path):

    print(f"\nLoading {file_path.name}")

    parquet_file = pq.ParquetFile(file_path)

    expected_rows = parquet_file.metadata.num_rows

    _, year, month = file_path.stem.split("_")

    year = int(year)
    month = int(month)

    integer_columns = [
        "scheduled_departure",
        "actual_departure",
        "scheduled_arrival",
        "actual_arrival"
    ]

    with connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                DELETE FROM staging.flights
                WHERE year = %s AND month = %s
                """,
                (year, month)
            )

            for batch in parquet_file.iter_batches(
                batch_size=100000
            ):

                df = batch.to_pandas()

                if not (
                    (df["year"] == year) &
                    (df["month"] == month)
                ).all():
                    raise ValueError("Unexpected flight month")

                for column in integer_columns:
                    df[column] = df[column].astype("Int64")

                buffer = StringIO()

                df.to_csv(
                    buffer,
                    index=False,
                    header=False,
                    na_rep=r"\N"
                )

                buffer.seek(0)

                columns = sql.SQL(", ").join(
                    sql.Identifier(column)
                    for column in df.columns
                )

                copy_query = sql.SQL(
                    r"""
                    COPY staging.flights ({})
                    FROM STDIN
                    WITH (FORMAT CSV, NULL '\N')
                    """
                ).format(columns)

                cursor.copy_expert(
                    copy_query.as_string(connection),
                    buffer
                )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM staging.flights
                WHERE year = %s AND month = %s
                """,
                (year, month)
            )

            loaded_rows = cursor.fetchone()[0]

            if loaded_rows != expected_rows:
                raise ValueError(
                    f"Expected {expected_rows}, got {loaded_rows}"
                )

    print(f"Successfully loaded {loaded_rows:,} records")

    return loaded_rows


def main():

    connection = get_connection()

    try:

        print("Connected to PostgreSQL")

        parquet_files = sorted(
            PROCESSED_DIR.glob("flights_*.parquet")
        )

        if not parquet_files:
            raise FileNotFoundError("No Parquet files found.")

        total_rows = 0

        for file_path in parquet_files:

            rows = load_file(connection, file_path)

            total_rows += rows

        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT COUNT(*) FROM staging.flights"
            )

            database_rows = cursor.fetchone()[0]

        print("\n===== POSTGRESQL LOAD SUMMARY =====")
        print(f"Files processed: {len(parquet_files)}")
        print(f"Records loaded: {total_rows:,}")
        print(f"Database records: {database_rows:,}")

        if total_rows != database_rows:
            raise ValueError("Record count mismatch")

        print("Data reconciliation successful.")

    finally:

        connection.close()
        print("Database connection closed")


if __name__ == "__main__":
    main()