import pandas as pd
import requests
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://transtats.bts.gov/PREZIP/"

year = 2025
month = 1

filename = (
    f"On_Time_Reporting_Carrier_On_Time_Performance_"
    f"1987_present_{year}_{month}.zip"
)

url = BASE_URL + filename

zip_path = RAW_DIR / filename

print(f"Downloading {filename}...")

response = requests.get(url, timeout=120)
response.raise_for_status()

with open(zip_path, "wb") as file:
    file.write(response.content)

print("Download complete.")

with zipfile.ZipFile(zip_path, "r") as zip_file:
    for file in zip_file.namelist():
        if file.endswith(".csv"):
            zip_file.extract(file, RAW_DIR)
            print(f"Extracted: {file}")

csv_path = next(RAW_DIR.glob("*.csv"))

df = pd.read_csv(csv_path, low_memory=False)

print(f"Total rows: {len(df):,}")
print(f"Total columns: {len(df.columns)}")
print(df.head())
print(df.columns.tolist())