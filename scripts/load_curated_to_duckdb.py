#!/usr/bin/env python3
"""Load curated parquet partitions into DuckDB raw.* tables for dbt."""

from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"

TABLES = [
    "accounts",
    "engagement",
    "tasks",
    "geo",
    "fx",
    "partner_metrics",
    "crm_events",
    "segment_tiers",
]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    curated = ROOT / "data" / "curated" / f"dt={args.date}"
    if not curated.exists():
        raise SystemExit(f"missing curated partition: {curated}")

    con = duckdb.connect(str(DB))
    con.execute("create schema if not exists raw")
    for table in TABLES:
        path = curated / table
        if not path.exists():
            print(f"skip missing {table}")
            continue
        # overwrite table with this partition (demo); production would append by date
        con.execute(
            f"""
            create or replace table raw.{table} as
            select * from read_parquet('{path.as_posix()}/**/*.parquet')
            """
        )
        n = con.execute(f"select count(*) from raw.{table}").fetchone()[0]
        print(f"loaded raw.{table} rows={n}")
    con.close()
    print(f"warehouse={DB}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
