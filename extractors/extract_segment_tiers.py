#!/usr/bin/env python3
"""Build / land Excel business reference: account segment tiers."""

from __future__ import annotations

import argparse
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from extractors.landing import ROOT, raw_path, write_manifest

SOURCE = "segment_tiers"
CADENCE = "on_change"
REF_XLSX = ROOT / "data" / "reference" / "segment_tiers.xlsx"


def ensure_reference_file() -> Path:
    REF_XLSX.parent.mkdir(parents=True, exist_ok=True)
    if not REF_XLSX.exists():
        df = pd.DataFrame(
            [
                {"segment_code": "ENT", "tier": "Enterprise", "min_posts": 8, "region_focus": "Americas"},
                {"segment_code": "MID", "tier": "Mid-Market", "min_posts": 4, "region_focus": "Europe"},
                {"segment_code": "SMB", "tier": "SMB", "min_posts": 0, "region_focus": "Global"},
            ]
        )
        df.to_excel(REF_XLSX, index=False)
    return REF_XLSX


def extract(run_date: str) -> dict:
    src = ensure_reference_file()
    out_dir = raw_path(SOURCE, run_date)
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "segment_tiers.xlsx"
    shutil.copy2(src, dest)
    # Also land a JSON snapshot for Spark-friendly reads
    df = pd.read_excel(dest)
    records = df.to_dict(orient="records")
    for row in records:
        row["source_system"] = SOURCE
        row["extracted_at"] = datetime.now(timezone.utc).isoformat()
        row["run_date"] = run_date
    json_path = out_dir / "part-000.json"
    with json_path.open("w", encoding="utf-8") as f:
        import json

        for row in records:
            f.write(json.dumps(row) + "\n")
    write_manifest(
        SOURCE,
        run_date,
        row_count=len(records),
        files=[dest.name, json_path.name],
        extra={"auth": "file", "cadence": CADENCE, "reference": str(src.relative_to(ROOT))},
    )
    return {"source": SOURCE, "rows": len(records), "path": str(dest)}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    print(extract(args.date))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
