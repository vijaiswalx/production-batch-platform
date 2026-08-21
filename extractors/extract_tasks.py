#!/usr/bin/env python3
"""Extract tasks/todos from JSONPlaceholder /todos (public)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from extractors.landing import write_json_records, write_manifest

SOURCE = "tasks"
URL = "https://jsonplaceholder.typicode.com/todos"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    todos = resp.json()
    records = []
    for t in todos:
        records.append(
            {
                "task_id": t["id"],
                "account_id": t["userId"],
                "title": t["title"],
                "completed": bool(t["completed"]),
                "status_code": "DONE" if t["completed"] else "OPEN",
                "source_system": SOURCE,
                "extracted_at": datetime.now(timezone.utc).isoformat(),
                "run_date": run_date,
            }
        )
    path = write_json_records(SOURCE, run_date, records)
    write_manifest(SOURCE, run_date, row_count=len(records), files=[path.name], extra={"url": URL, "auth": "public", "cadence": CADENCE})
    return {"source": SOURCE, "rows": len(records), "path": str(path)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    print(extract(args.date))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
