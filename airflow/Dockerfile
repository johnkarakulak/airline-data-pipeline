FROM apache/airflow:3.4.1

USER airflow

RUN python -m venv /opt/airflow/pipeline-env && \
    /opt/airflow/pipeline-env/bin/pip install --no-cache-dir \
    pandas \
    numpy \
    requests \
    sqlalchemy \
    psycopg2-binary \
    python-dotenv \
    pyarrow

RUN python -m venv /opt/airflow/dbt-env && \
    /opt/airflow/dbt-env/bin/pip install --no-cache-dir \
    "dbt-core>=1.11,<2" \
    "dbt-postgres>=1.10,<2"