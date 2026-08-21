#!/usr/bin/env python3
"""Extract engagement posts from JSONPlaceholder /posts (public)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from extractors.landing import write_json_records, write_manifest

SOURCE = "engagement"
URL = "https://jsonplaceholder.typicode.com/posts"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    posts = resp.json()
    records = []
    for post in posts:
        records.append(
            {
                "post_id": post["id"],
                "account_id": post["userId"],
                "title": post["title"],
                "body": post["body"],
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
