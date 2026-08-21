"""Airflow DAG: daily batch partition.

Tasks: extract → transform → load → dbt_run → dbt_test → reporting_views → dq_check
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

ROOT = Path(__file__).resolve().parents[2]
PY = f"cd {ROOT} && . .venv/bin/activate && export PYTHONPATH={ROOT}"

default_args = {
    "owner": "data-eng",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
    "execution_timeout": timedelta(minutes=30),
}

with DAG(
    dag_id="pbp_daily_partition",
    description="Production batch platform daily partition",
    default_args=default_args,
    start_date=datetime(2026, 8, 1),
    schedule="@daily",
    catchup=False,
    tags=["batch", "pbp"],
) as dag:
    run_date = "{{ ds }}"

    extract = BashOperator(
        task_id="extract_all",
        bash_command=f"{PY} && python extractors/run_all.py --date {run_date}",
    )
    transform = BashOperator(
        task_id="transform",
        bash_command=f"{PY} && python spark/transform_daily.py --date {run_date}",
    )
    load = BashOperator(
        task_id="load",
        bash_command=f"{PY} && python scripts/load_curated_to_duckdb.py --date {run_date}",
    )
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=f"{PY} && export DBT_PROFILES_DIR={ROOT}/dbt && cd dbt && dbt run --target duckdb",
    )
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=f"{PY} && export DBT_PROFILES_DIR={ROOT}/dbt && cd dbt && dbt test --target duckdb",
    )
    reporting_views = BashOperator(
        task_id="reporting_views",
        bash_command=f"{PY} && python scripts/apply_reporting_views.py",
    )
    dq_check = BashOperator(
        task_id="dq_check",
        bash_command=f"{PY} && python scripts/dq_check.py --date {run_date}",
    )

    extract >> transform >> load >> dbt_run >> dbt_test >> reporting_views >> dq_check
