# U.S. Airline Performance Data Pipeline

Between January 2025 and October 2026, U.S. domestic flights accumulated nearly 210 million minutes of reported delays. That's roughly 400 years of combined delay time.

I was curious about what caused these delays, which airlines were the most reliable, and whether certain airports or times of year were more prone to disruptions. I built an end-to-end data pipeline using publicly available flight records from the U.S. Bureau of Transportation Statistics to explore these questions.

The project covers **12.9 million flights, 14 airlines and 364 airports**, with automated monthly processing through Apache Airflow.

**Tools used:** Python, Pandas, SQL, PostgreSQL, Apache Airflow, Docker, dbt, Databricks, PySpark, Delta Lake, Parquet, Power BI, DAX, Git

[Power BI Dashboard](dashboard/Airline_Performance_Dashboard.pbix) · [SQL Analysis](sql/02_flight_analysis.sql) · [Airflow Pipeline](airflow/dags/airline_pipeline.py) · [Databricks Notebook](notebooks/01_flight_processing.ipynb)

## Dashboard

### Executive Overview

![Executive Overview](docs/executive_overview.png)

### Airport & Delay Analysis

![Airport and Delay Analysis](docs/airport_delay_analysis.png)

## Key Findings

- **77.32%** of measured arrivals were on time, with an average arrival delay of 8.61 minutes.
- **214,650 flights** were cancelled, representing 1.66% of all scheduled flights.
- Cancellations increased **40.3%** between January–October 2025 and January–October 2026.
- Dallas/Fort Worth (DFW) had the highest average departure delay at **19.6 minutes** among airports with at least 50,000 measured departures.
- Planes arriving late from previous flights accounted for **83.5 million delay minutes**, more than any other reported cause.

## How It Works

### Data Collection and Processing

I built a Python script that checks for newly published flight records each month and skips previously downloaded files. Using Pandas and PyArrow, I cleaned the data, selected the columns needed for analysis and converted the CSV files into compressed Parquet files.

This reduced the processed dataset from **5.45 GiB to 245 MiB, a 95.6% reduction in storage size.**

### Database and Data Modeling

I loaded the processed records into PostgreSQL in batches of 100,000 rows. Each month's records are replaced within a transaction so the pipeline can be rerun without accumulating duplicates.

Using SQL and dbt, I organized the data into eight models, including a flight fact view, three dimension tables and three reporting tables for airline performance, airport performance and delay trends.

I also implemented **22 automated data quality tests** to check the reliability of the data.

![dbt lineage from staging to the three reporting tables](docs/dbt_lineage.png)

### Distributed Processing

I processed the same dataset separately in Databricks using PySpark to explore how distributed processing works with larger datasets.

I created Silver and Gold tables in Delta Lake and implemented incremental updates using MERGE, allowing new records to be inserted and existing records to be updated without rebuilding the entire table.

### Automation

I containerized PostgreSQL and Apache Airflow using Docker and created a six-stage pipeline scheduled to run on the first of every month.

![Six stages of the Airflow pipeline](docs/airflow_dag.png)

The pipeline handles extraction, validation, transformation, Parquet verification, database loading and dbt testing. Each failed task is configured to retry twice.

The pipeline runs locally while Docker and Airflow are active. Databricks processing and Power BI refreshes are performed separately.

### Visualization

I connected Power BI to the three reporting tables and created DAX measures for on-time performance, cancellation rates and weighted average delays.

The two interactive dashboard pages allow users to explore performance by year, airline and airport without importing all 12.9 million individual flight records.

## Things I Had to Consider

**Missing data.** During validation, I found a completed flight with no recorded arrival delay. I retained the record and flagged the missing value. Replacing it with zero would have incorrectly counted the flight as arriving on time.

**Airport rankings.** Smaller airports initially dominated the delay rankings because they had relatively few flights. I introduced a minimum of 50,000 measured departures to make comparisons more meaningful.

**Incomplete years.** Since the available 2026 data only extended through October, I compared the first ten months of both years when calculating changes in cancellations.

## Running the Project

[View setup instructions](docs/setup.md)

## Data Source

[U.S. Department of Transportation — Bureau of Transportation Statistics](https://www.transtats.bts.gov/)

Reporting Carrier On-Time Performance dataset.
