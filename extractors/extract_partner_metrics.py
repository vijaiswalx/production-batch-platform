#!/usr/bin/env python3
"""Extract partner metrics using API-key auth (httpbin)."""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

from extractors.landing import ROOT, write_json_records, write_manifest

load_dotenv(ROOT / ".env")

SOURCE = "partner_metrics"
URL = "https://httpbin.org/headers"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    api_key = os.getenv("PARTNER_API_KEY", "demo-partner-key")
    resp = requests.get(URL, headers={"X-API-Key": api_key}, timeout=30)
    resp.raise_for_status()
    headers = resp.json().get("headers", {})
    # Deterministic synthetic partner KPIs keyed by run_date for idempotent demos
    seed = sum(ord(c) for c in run_date)
    records = [
        {
            "metric_id": f"pm-{run_date}-{i}",
            "partner_code": code,
            "metric_name": name,
            "metric_value": ((seed * (i + 3)) % 97) + 10,
            "api_key_accepted": "X-Api-Key" in headers or "X-API-Key" in headers,
            "source_system": SOURCE,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "run_date": run_date,
        }
        for i, (code, name) in enumerate(
            [("P1", "impressions"), ("P2", "clicks"), ("P3", "conversions")], start=1
        )
    ]
    path = write_json_records(SOURCE, run_date, records)
    write_manifest(
        SOURCE,
        run_date,
        row_count=len(records),
        files=[path.name],
        extra={"url": URL, "auth": "api_key", "cadence": CADENCE},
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
