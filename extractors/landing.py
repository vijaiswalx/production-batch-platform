"""Shared landing-zone helpers (local stand-in for S3/GCS)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def landing_root() -> Path:
    return ROOT / os.getenv("LANDING_ROOT", "data/landing")


def curated_root() -> Path:
    return ROOT / os.getenv("CURATED_ROOT", "data/curated")


def raw_path(source: str, run_date: str) -> Path:
    """raw/{source}/dt=YYYY-MM-DD/"""
    return landing_root() / "raw" / source / f"dt={run_date}"


def write_json_records(source: str, run_date: str, records: list[dict], filename: str = "part-000.json") -> Path:
    out_dir = raw_path(source, run_date)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / filename
    with out_file.open("w", encoding="utf-8") as f:
        for row in records:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return out_file


def write_manifest(source: str, run_date: str, *, row_count: int, files: list[str], status: str = "success", extra: dict | None = None) -> Path:
    out_dir = raw_path(source, run_date)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "source": source,
        "run_date": run_date,
        "row_count": row_count,
        "files": files,
        "status": status,
        "written_at": datetime.now(timezone.utc).isoformat(),
        **(extra or {}),
    }
    path = out_dir / "_manifest.json"
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return path
