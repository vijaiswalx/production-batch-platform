# Demo runbook

## One daily partition

```bash
cd production-batch-platform
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env

export RUN_DATE=$(date -u +%F)
python scripts/run_daily_partition.py --date "$RUN_DATE"
```

Equivalent steps:

```bash
python extractors/run_all.py --date "$RUN_DATE"
python spark/transform_daily.py --date "$RUN_DATE"
python scripts/load_curated_to_duckdb.py --date "$RUN_DATE"
bash scripts/run_dbt.sh
python scripts/apply_reporting_views.py
python scripts/dq_check.py --date "$RUN_DATE"
```

## Reset a partition

```bash
rm -rf data/landing/raw/*/dt=$RUN_DATE data/curated/dt=$RUN_DATE
python scripts/run_daily_partition.py --date "$RUN_DATE"
```
