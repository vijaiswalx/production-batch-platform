#!/usr/bin/env python3
"""Extract geo reference from Countries API (public)."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

import requests

from extractors.landing import write_json_records, write_manifest

SOURCE = "geo"
URL = "https://www.apicountries.com/countries"
CADENCE = "daily"


def extract(run_date: str) -> dict:
    resp = requests.get(URL, timeout=60)
    resp.raise_for_status()
    countries = resp.json()
    if not isinstance(countries, list):
        raise RuntimeError(f"unexpected geo payload: {type(countries)}")
    records = []
    for c in countries:
        if not isinstance(c, dict):
            continue
        records.append(
            {
                "country_code": c.get("alpha2Code") or c.get("cioc"),
                "country_name": c.get("name"),
                "region": c.get("region"),
                "subregion": c.get("subregion"),
                "capital": c.get("capital"),
                "population": c.get("population"),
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
