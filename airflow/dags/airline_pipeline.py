from datetime import datetime, timedelta, timezone

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


PYTHON = "/opt/airflow/pipeline-env/bin/python"
DBT = "/opt/airflow/dbt-env/bin/dbt"
SRC = "/opt/pipeline/src"
DBT_DIR = "/opt/pipeline/airline_analytics"


default_args = {
    "owner": "john",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="airline_data_pipeline",
    description="US airline flight ingestion and analytics pipeline",
    default_args=default_args,
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    schedule="0 12 1 * *",
    catchup=False,
    max_active_runs=1,
    tags=["airline", "etl", "dbt", "postgres"],
) as dag:

    extract = BashOperator(
        task_id="extract_flights",
        bash_command=f"{PYTHON} {SRC}/extract.py",
    )

    validate = BashOperator(
        task_id="validate_raw_data",
        bash_command=f"{PYTHON} {SRC}/validate.py",
    )

    transform = BashOperator(
        task_id="transform_to_parquet",
        bash_command=f"{PYTHON} {SRC}/transform.py",
    )

    verify = BashOperator(
        task_id="verify_parquet",
        bash_command=f"{PYTHON} {SRC}/verify_parquet.py",
    )

    load = BashOperator(
        task_id="load_postgres",
        bash_command=f"{PYTHON} {SRC}/load_postgres.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build_and_test",
        bash_command=f"{DBT} build --profiles-dir .",
        cwd=DBT_DIR,
    )

    extract >> validate >> transform >> verify >> load >> dbt_build