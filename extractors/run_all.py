#!/usr/bin/env python3
"""Run all extractors for a partition date (idempotent re-run overwrites the date folder)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from extractors.extract_accounts import extract as extract_accounts
from extractors.extract_crm_events import extract as extract_crm
from extractors.extract_engagement import extract as extract_engagement
from extractors.extract_fx import extract as extract_fx
from extractors.extract_geo import extract as extract_geo
from extractors.extract_partner_metrics import extract as extract_partner
from extractors.extract_segment_tiers import extract as extract_tiers
from extractors.extract_tasks import extract as extract_tasks


EXTRACTORS = [
    extract_accounts,
    extract_engagement,
    extract_tasks,
    extract_geo,
    extract_fx,
    extract_partner,
    extract_crm,
    extract_tiers,
]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True, help="YYYY-MM-DD partition")
    args = p.parse_args()
    results = []
    for fn in EXTRACTORS:
        results.append(fn(args.date))
        print(f"ok {results[-1]}")
    print(f"done sources={len(results)} date={args.date}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
