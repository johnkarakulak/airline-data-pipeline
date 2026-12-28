import requests
import zipfile
from pathlib import Path
from datetime import date


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
BASE_URL = "https://transtats.bts.gov/PREZIP/"

RAW_DIR.mkdir(parents=True, exist_ok=True)

def extract_month(year, month):

    filename = (
        f"On_Time_Reporting_Carrier_On_Time_Performance_"
        f"1987_present_{year}_{month}.zip"
    )

    url = BASE_URL + filename

    zip_path = RAW_DIR / filename

    csv_path = RAW_DIR / f"flights_{year}_{month:02d}.csv"

    if csv_path.exists():
        print(f"Skipping {year}-{month:02d}: already extracted")
        return

    temp_path = csv_path.with_suffix(".csv.part")

    try:
        print(f"Downloading {year}-{month:02d}...")

        response = requests.get(url, timeout=120)

        if response.status_code == 404:
            print(f"Data unavailable for {year}-{month:02d}")
            return

        response.raise_for_status()

        with open(zip_path, "wb") as file:
            file.write(response.content)

        with zipfile.ZipFile(zip_path, "r") as zip_file:
            csv_files = [
                name for name in zip_file.namelist()
                if name.lower().endswith(".csv")
            ]

            if len(csv_files) != 1:
                raise ValueError("Expected exactly one CSV file")

            with zip_file.open(csv_files[0]) as source:
                with open(temp_path, "wb") as target:
                    while chunk := source.read(1024 * 1024):
                        target.write(chunk)

        temp_path.replace(csv_path)

        print(f"Successfully extracted {csv_path.name}")

    except (requests.RequestException, zipfile.BadZipFile,
            OSError, ValueError) as error:
        print(f"Failed {year}-{month:02d}: {error}")

    finally:
        temp_path.unlink(missing_ok=True)

def main():
    today = date.today()

    for year in range(2025, today.year + 1):
        for month in range(1, 13):

            if date(year, month, 1) > today:
                break

            extract_month(year, month)


if __name__ == "__main__":
    main()