# Architecture & lineage

```
Source systems (REST APIs + Excel)
        ↓ extractors/ (Python; one PySpark path in transform)
Landing: data/landing/raw/{source}/dt=YYYY-MM-DD/
        ↓ spark/transform_daily.py
Curated: data/curated/dt=YYYY-MM-DD/
        ↓ dbt seed/load + models
Warehouse: staging → intermediate → marts
        ↓
BI dashboards
        ↑
Airflow DAG: extract → transform → load → dbt_run → dbt_test → dq_check
```

## Investigation order (lineage)

**Source → Transform → Landing → Warehouse → BI**

Example metric walk (task completion rate):

1. BI card / view `marts.fct_task_daily`
2. dbt model `fct_task_daily` ← `stg_tasks` + `stg_accounts`
3. Curated parquet from Spark transform
4. Landing `raw/tasks/dt=…/part-000.json`
5. API `GET https://jsonplaceholder.typicode.com/todos`

## Local vs cloud landing

| Concern | This repo | Production analogue |
|---------|-----------|---------------------|
| Object store | `data/landing/` | S3 / GCS |
| Path layout | `raw/{source}/dt=YYYY-MM-DD/` | same |
| Immutability | date partition rewrite on intentional re-run | write-once + late path |
| IAM | see `docs/iam.md` | pipeline SA write-only to raw |
