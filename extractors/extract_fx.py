#!/usr/bin/env python3
"""Extract FX rates from Frankfurter API (public)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from extractors.landing import write_json_records, write_manifest

SOURCE = "fx"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    url = f"https://api.frankfurter.app/{run_date}?from=USD"
    resp = requests.get(url, timeout=30)
    # Frankfurter may 404 for future/weekend — fall back to latest
    if resp.status_code == 404:
        url = "https://api.frankfurter.app/latest?from=USD"
        resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    rate_date = payload.get("date", run_date)
    records = []
    for currency, rate in (payload.get("rates") or {}).items():
        records.append(
            {
                "base_currency": payload.get("base", "USD"),
                "quote_currency": currency,
                "rate": rate,
                "rate_date": rate_date,
                "source_system": SOURCE,
                "extracted_at": datetime.now(timezone.utc).isoformat(),
                "run_date": run_date,
            }
        )
    path = write_json_records(SOURCE, run_date, records)
    write_manifest(SOURCE, run_date, row_count=len(records), files=[path.name], extra={"url": url, "auth": "public", "cadence": CADENCE})
    return {"source": SOURCE, "rows": len(records), "path": str(path)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    print(extract(args.date))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
