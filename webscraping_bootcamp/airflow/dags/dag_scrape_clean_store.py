import os
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

SCRIPTS = "/opt/airflow/dags/scripts"
DATA_DIR = "/opt/airflow/data"

with DAG(
    "ws_scrape_clean_store",
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    default_args={"owner": "airflow", "retries": 1, "retry_delay": timedelta(minutes=2)},
    tags=["demo"],
) as dag:

    setup = BashOperator(
        task_id="setup_deps",
        bash_command="pip install --no-cache-dir -r /opt/airflow/dags/requirements_dag.txt",
    )

    scrape = BashOperator(
        task_id="scrape_books",
        bash_command=f"python {SCRIPTS}/01_requests_bs4.py && ls -lh {DATA_DIR}",
        env={"DATA_DIR": DATA_DIR},
    )

    clean = BashOperator(
        task_id="clean_books",
        bash_command=f"python {SCRIPTS}/06_dataclean_validate.py && ls -lh {DATA_DIR}",
        env={"DATA_DIR": DATA_DIR},
    )

    show = BashOperator(
        task_id="show_count",
        bash_command=(
            "python - <<'PY'\n"
            "import pandas as pd\n"
            f"df = pd.read_parquet('{DATA_DIR}/books_clean.parquet')\n"
            "print('Final rows:', len(df))\n"
            "print(df.head(3))\n"
            "PY\n"
        ),
    )

    setup >> scrape >> clean >> show
