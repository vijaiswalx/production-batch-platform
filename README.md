# Production Batch Data Platform

Orchestrated batch analytics: multi-source ingest → landing zone → PySpark transform → warehouse (dbt) → BI, with Airflow, data quality checks, and change-control docs.

**GitHub:** https://github.com/vijaiswalx/production-batch-platform

```
REST APIs + Excel reference
        ↓ extract (Python / PySpark)
Landing  raw/{source}/dt=YYYY-MM-DD/
        ↓ transform (PySpark)
Curated / warehouse staging
        ↓ dbt staging → marts
Power BI
        ↑
Airflow: extract → transform → load → dbt → dq_check
```

## Stack

| Layer | Technology |
|-------|------------|
| Extract | Python, PySpark |
| Landing | Local filesystem (`data/landing`) — S3/GCS-compatible layout |
| Transform | PySpark |
| Warehouse | DuckDB (local) |
| Modeling | dbt |
| Orchestration | Apache Airflow (optional; `requirements-airflow.txt`) |
| BI | Power BI (marts + reporting views) |

## Sources

| Source | Type | Auth | Cadence |
|--------|------|------|---------|
| `accounts` | JSONPlaceholder `/users` | public | daily |
| `engagement` | JSONPlaceholder `/posts` | public | daily |
| `tasks` | JSONPlaceholder `/todos` | public | daily |
| `geo` | Countries API | public | daily |
| `fx` | Frankfurter FX | public | daily |
| `partner_metrics` | httpbin echo feed | API key | daily |
| `crm_events` | httpbin echo feed | Bearer | daily |
| `segment_tiers` | Excel reference | file | static / on change |

## Quickstart (local)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env

# Run one daily partition (UTC date)
python scripts/run_daily_partition.py --date $(date -u +%F)

# Or step by step:
python extractors/run_all.py --date $(date -u +%F)
python spark/transform_daily.py --date $(date -u +%F)
python scripts/load_curated_to_duckdb.py --date $(date -u +%F)
bash scripts/run_dbt.sh
python scripts/apply_reporting_views.py
python scripts/dq_check.py --date $(date -u +%F)
```

## Model inventory

| Layer | Objects |
|-------|---------|
| Landing | 8 sources under `raw/{source}/dt=` |
| Staging | `stg_accounts`, `stg_engagement`, `stg_tasks`, `stg_geo`, `stg_fx`, `stg_partner_metrics`, `stg_crm_events`, `stg_segment_tiers` |
| Intermediate | `int_accounts_enriched`, `int_account_task_daily` |
| Marts | `dim_account`, `dim_segment`, `dim_geo`, `fct_engagement_daily` (incremental), `fct_task_daily`, `fct_partner_daily`, `fct_crm_daily`, `rpt_account_tenure_proxy` |
| SQL views | `reporting.v_task_completion`, `v_engagement_by_tier`, `v_partner_performance` |

## Documentation

- [Architecture & lineage](./docs/architecture.md)
- [Source catalog](./docs/sources.md)
- [Demo runbook](./docs/demo-runbook.md)
- [IAM / roles](./docs/iam.md)
- [CRQs](./docs/crq/) · [Requirements](./docs/requirements/) · [Incidents](./docs/incidents/)

## Layout

```
extractors/   API + file extractors
spark/        Daily transform job
dbt/          Staging → intermediate → marts
airflow/dags/ Orchestration DAG
sql/          Views + DQ SQL
docs/         Runbooks, CRQs, incidents, requirements
dashboards/   BI inventory
```
