#!/usr/bin/env python3
"""PySpark extract+transform for engagement posts (reads landing, writes curated).

Also standardizes other landed sources for the daily partition.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql import types as T

ROOT = Path(__file__).resolve().parents[1]


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("pbp-transform-daily")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.session.timeZone", "UTC")
        .getOrCreate()
    )


def read_jsonl(spark: SparkSession, path: Path):
    if not path.exists():
        return None
    return spark.read.json(str(path))


def transform(run_date: str) -> None:
    spark = build_spark()
    spark.sparkContext.setLogLevel("WARN")
    landing = ROOT / "data" / "landing" / "raw"
    curated = ROOT / "data" / "curated" / f"dt={run_date}"
    curated.mkdir(parents=True, exist_ok=True)

    # --- PySpark primary extract/transform: engagement ---
    eng_path = landing / "engagement" / f"dt={run_date}" / "part-000.json"
    eng = read_jsonl(spark, eng_path)
    if eng is None:
        raise SystemExit(f"missing engagement landing data: {eng_path}")

    eng_curated = (
        eng.withColumn("post_id", F.col("post_id").cast("int"))
        .withColumn("account_id", F.col("account_id").cast("int"))
        .withColumn("title", F.trim(F.col("title")))
        .withColumn("body", F.trim(F.col("body")))
        .withColumn("title_len", F.length("title"))
        .withColumn("body_len", F.length("body"))
        .withColumn("run_date", F.lit(run_date))
        .filter(F.col("post_id").isNotNull() & F.col("account_id").isNotNull())
    )
    eng_out = curated / "engagement"
    eng_curated.write.mode("overwrite").parquet(str(eng_out))

    # Join Excel/JSON segment tiers onto accounts for curated dim
    acct = read_jsonl(spark, landing / "accounts" / f"dt={run_date}" / "part-000.json")
    tiers = read_jsonl(spark, landing / "segment_tiers" / f"dt={run_date}" / "part-000.json")
    tasks = read_jsonl(spark, landing / "tasks" / f"dt={run_date}" / "part-000.json")
    partner = read_jsonl(spark, landing / "partner_metrics" / f"dt={run_date}" / "part-000.json")
    crm = read_jsonl(spark, landing / "crm_events" / f"dt={run_date}" / "part-000.json")
    fx = read_jsonl(spark, landing / "fx" / f"dt={run_date}" / "part-000.json")
    geo = read_jsonl(spark, landing / "geo" / f"dt={run_date}" / "part-000.json")

    if acct is not None:
        post_counts = eng_curated.groupBy("account_id").agg(F.count("*").alias("post_count"))
        acct2 = acct.join(post_counts, on="account_id", how="left").fillna({"post_count": 0})
        if tiers is not None:
            # Assign segment by post_count thresholds
            acct2 = acct2.crossJoin(tiers.select("segment_code", "tier", "min_posts")).filter(
                F.col("post_count") >= F.col("min_posts")
            )
            w = (
                acct2.groupBy("account_id")
                .agg(F.max("min_posts").alias("best_min"))
            )
            acct2 = (
                acct2.join(w, on="account_id")
                .filter(F.col("min_posts") == F.col("best_min"))
                .drop("best_min")
            )
        acct2.write.mode("overwrite").parquet(str(curated / "accounts"))

    for name, df in [
        ("tasks", tasks),
        ("partner_metrics", partner),
        ("crm_events", crm),
        ("fx", fx),
        ("geo", geo),
        ("segment_tiers", tiers),
    ]:
        if df is not None:
            df.write.mode("overwrite").parquet(str(curated / name))

    # Manifest
    manifest = {
        "run_date": run_date,
        "outputs": [p.name for p in curated.iterdir() if p.is_dir()],
    }
    (curated / "_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest))
    spark.stop()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", required=True)
    args = p.parse_args()
    transform(args.date)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
