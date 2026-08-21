#!/usr/bin/env python3
"""Extract accounts from JSONPlaceholder /users (public)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from extractors.landing import write_json_records, write_manifest

SOURCE = "accounts"
URL = "https://jsonplaceholder.typicode.com/users"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    users = resp.json()
    records = []
    for u in users:
        records.append(
            {
                "account_id": u["id"],
                "name": u["name"],
                "username": u["username"],
                "email": u["email"],
                "city": u.get("address", {}).get("city"),
                "company": u.get("company", {}).get("name"),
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
    p.add_argument("--date", required=True, help="Partition date YYYY-MM-DD")
    args = p.parse_args()
    result = extract(args.date)
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
