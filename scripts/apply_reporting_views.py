#!/usr/bin/env python3
"""Apply hand-written reporting views to the DuckDB warehouse."""

from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "warehouse.duckdb"
SQL = ROOT / "sql" / "views" / "reporting_views.sql"


def main() -> int:
    if not DB.exists():
        raise SystemExit(f"missing {DB} — run load + dbt first")
    con = duckdb.connect(str(DB))
    con.execute("create schema if not exists reporting")
    for stmt in SQL.read_text().split(";"):
        stmt = stmt.strip()
        if stmt:
            con.execute(stmt)
    con.close()
    print(f"applied {SQL.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
