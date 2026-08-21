#!/usr/bin/env python3
"""Run extract → spark → load → dbt → dq for one partition date."""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd, cwd=ROOT)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    p.add_argument("--skip-spark", action="store_true")
    p.add_argument("--skip-dbt", action="store_true")
    args = p.parse_args()
    py = sys.executable
    run([py, str(ROOT / "extractors" / "run_all.py"), "--date", args.date])
    if not args.skip_spark:
        run([py, str(ROOT / "spark" / "transform_daily.py"), "--date", args.date])
        run([py, str(ROOT / "scripts" / "load_curated_to_duckdb.py"), "--date", args.date])
    if not args.skip_dbt:
        run(["bash", str(ROOT / "scripts" / "run_dbt.sh")])
        run([py, str(ROOT / "scripts" / "apply_reporting_views.py")])
        run([py, str(ROOT / "scripts" / "dq_check.py"), "--date", args.date])
    print(f"partition ready date={args.date}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
