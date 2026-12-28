# Run locally

Use Docker Desktop with Linux containers, Git Bash and enough disk space for archives, extracted CSVs, Parquet, Docker images and database files. The first run downloads multiple gigabytes. Power BI Desktop is only needed to interact with the report.

## 1. Configure a fresh clone

```bash
git clone https://github.com/johnkarakulak/airline-data-pipeline.git
cd airline-data-pipeline
cp -n .env.example .env
cp -n airline_analytics/profiles.yml.example airline_analytics/profiles.yml
mkdir -p data/raw data/processed
```

Set POSTGRES_PASSWORD in the local .env file before starting PostgreSQL. Keep both local configuration files out of Git. Compose passes the database credentials into Airflow and uses postgres on port 5432 inside the Docker network.

## 2. Initialize PostgreSQL and Airflow

```bash
docker compose up -d --wait postgres
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < sql/01_create_tables.sql
docker compose build airflow
MSYS_NO_PATHCONV=1 docker compose run --rm --no-deps --user 0:0 --entrypoint sh airflow -c 'mkdir -p /opt/airflow/state && chown airflow:0 /opt/airflow/state && chmod 770 /opt/airflow/state'
docker compose up -d airflow
docker compose ps
```

The permissions command gives Airflow write access to its SQLite metadata directory on a fresh volume. This standalone setup is intended for local use.

## 3. Run and verify

Open [Airflow](http://localhost:8080) using the local standalone login. Check `docker compose logs airflow` for startup and login details. Keep credentials private. Unpause **airline_data_pipeline** and check for an active run before triggering one manually.

After all six tasks succeed, check monthly coverage and reconcile the totals with the dashboard.

```bash
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <<'SQL'
SELECT year_month, total_flights, cancelled_flights
FROM analytics.mart_delay_trends ORDER BY year_month;

SELECT SUM(total_flights) AS flights, SUM(cancelled_flights) AS cancellations
FROM analytics.mart_delay_trends;
SQL
```

The pictured snapshot contains 22 months. Later runs can include additional releases. Review the extraction and verification logs for failed downloads or schema mismatches. Some checks print warnings without failing the task, so a green DAG alone cannot establish complete coverage.

## 4. Refresh Power BI

Open the PBIX file in Power BI Desktop. Connect to PostgreSQL at **localhost:5433** using **airline_db** and the local credentials, adjusting the data source if you changed the defaults. Select **Home → Refresh**. Update the overview subtitle if the reporting period changes.

## Monthly operation

Airflow schedules the DAG at **12:00 UTC on the first day of each month** with two retries per failed task and one active run at a time. The laptop must be awake with Docker and Airflow running and the DAG unpaused. Historical catchup is disabled. If a run is missed, check the run history and trigger manually if needed.

Start existing services with `docker compose up -d` and stop them with `docker compose stop`. PostgreSQL and Airflow state use named volumes. Removing those volumes deletes their stored state. Power BI refresh and the Databricks notebook remain manual steps.
