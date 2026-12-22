import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from airflow import DAG
from airflow.operators.python import PythonOperator


PROJECT_ROOT = Path(
    os.environ.get(
        "DATAPULSE_PROJECT_ROOT",
        Path(__file__).resolve().parents[3]
    )
)

INGESTION_SCRIPT = (
    PROJECT_ROOT / "datapulse" / "ingestion" / "load_data.py"
)

DBT_PROJECT = PROJECT_ROOT / "novamart_dbt"


def ingest_data():
    subprocess.run(
        [sys.executable, str(INGESTION_SCRIPT)],
        cwd=str(PROJECT_ROOT),
        check=True
    )


def run_dbt():
    dbt = shutil.which("dbt")

    if not dbt:
        raise RuntimeError("dbt executable not found in Airflow environment")

    subprocess.run(
        [dbt, "run"],
        cwd=str(DBT_PROJECT),
        check=True
    )


def test_dbt():
    dbt = shutil.which("dbt")

    if not dbt:
        raise RuntimeError("dbt executable not found in Airflow environment")

    subprocess.run(
        [dbt, "test"],
        cwd=str(DBT_PROJECT),
        check=True
    )


default_args = {
    "owner": "datapulse",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="datapulse_daily_pipeline",
    description="NovaMart data ingestion and dbt transformation pipeline",
    default_args=default_args,
    start_date=datetime(2026, 12, 22, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["datapulse", "postgres", "dbt"],
) as dag:

    ingestion_task = PythonOperator(
        task_id="ingest_data",
        python_callable=ingest_data,
    )

    dbt_run_task = PythonOperator(
        task_id="dbt_run",
        python_callable=run_dbt,
    )

    dbt_test_task = PythonOperator(
        task_id="dbt_test",
        python_callable=test_dbt,
    )

    ingestion_task >> dbt_run_task >> dbt_test_task
