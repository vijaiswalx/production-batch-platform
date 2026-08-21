# Architecture & lineage

```
Source systems (REST APIs + Excel)
        ↓ extractors/ (Python; PySpark transform for engagement + joins)
Landing: data/landing/raw/{source}/dt=YYYY-MM-DD/
        ↓ spark/transform_daily.py
Curated: data/curated/dt=YYYY-MM-DD/
        ↓ scripts/load_curated_to_duckdb.py
Warehouse: staging → intermediate → marts
        ↓ sql/views/reporting_views.sql
BI (Power BI / reporting views)
        ↑
Airflow DAG: extract → transform → load → dbt_run → dbt_test → reporting_views → dq_check
```

## Investigation order

**Source → Landing → Transform → Warehouse → BI**

Example metric walk (task completion rate):

1. Reporting view `reporting.v_task_completion` / mart `fct_task_daily`
2. dbt model `fct_task_daily` ← `stg_tasks` + `dim_account`
3. Curated parquet from Spark (`data/curated/dt=…/tasks`)
4. Landing `raw/tasks/dt=…/part-000.json`
5. API `GET https://jsonplaceholder.typicode.com/todos`

## Local vs cloud landing

| Concern | This repo | Production analogue |
|---------|-----------|---------------------|
| Object store | `data/landing/` | S3 / GCS |
| Path layout | `raw/{source}/dt=YYYY-MM-DD/` | same |
| Immutability | date partition rewrite on intentional re-run | write-once + late path |
| IAM | see `docs/iam.md` | pipeline SA write-only to raw |
