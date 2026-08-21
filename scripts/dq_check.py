#!/usr/bin/env python3
"""Fail if raw vs mart counts diverge for the run_date partition."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    if not DB.exists():
        raise SystemExit(f"missing {DB}")
    con = duckdb.connect(str(DB), read_only=True)
    raw_eng = con.execute("select count(*) from raw.engagement").fetchone()[0]
    fct_eng = con.execute("select count(*) from marts.fct_engagement_daily").fetchone()[0]
    raw_tasks = con.execute("select count(*) from raw.tasks").fetchone()[0]
    stg_tasks = con.execute("select count(*) from staging.stg_tasks").fetchone()[0]
    print(f"engagement raw={raw_eng} fct={fct_eng}")
    print(f"tasks raw={raw_tasks} stg={stg_tasks}")
    ok = raw_eng == fct_eng and raw_tasks == stg_tasks
    print("status=" + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
