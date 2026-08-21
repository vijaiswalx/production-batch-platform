#!/usr/bin/env python3
"""Extract CRM events using Bearer token auth (httpbin)."""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

from extractors.landing import ROOT, write_json_records, write_manifest

load_dotenv(ROOT / ".env")

SOURCE = "crm_events"
URL = "https://httpbin.org/bearer"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    token = os.getenv("PARTNER_BEARER_TOKEN", "demo-bearer-token")
    resp = requests.get(URL, headers={"Authorization": f"Bearer {token}"}, timeout=30)
    resp.raise_for_status()
    auth_ok = bool(resp.json().get("authenticated"))
    seed = sum(ord(c) for c in run_date)
    event_types = ["login", "upgrade", "support_ticket", "churn_risk"]
    records = []
    for i, et in enumerate(event_types, start=1):
        records.append(
            {
                "event_id": f"crm-{run_date}-{i}",
                "account_id": ((seed + i) % 10) + 1,
                "event_type": et,
                "event_count": ((seed * i) % 20) + 1,
                "bearer_accepted": auth_ok,
                "source_system": SOURCE,
                "extracted_at": datetime.now(timezone.utc).isoformat(),
                "run_date": run_date,
            }
        )
    path = write_json_records(SOURCE, run_date, records)
    write_manifest(
        SOURCE,
        run_date,
        row_count=len(records),
        files=[path.name],
        extra={"url": URL, "auth": "bearer", "cadence": CADENCE},
    )
    return {"source": SOURCE, "rows": len(records), "path": str(path)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    print(extract(args.date))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
