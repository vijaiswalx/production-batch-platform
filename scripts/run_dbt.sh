#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export DBT_PROFILES_DIR="$ROOT/dbt"
cp -n "$ROOT/dbt/profiles.yml.example" "$ROOT/dbt/profiles.yml" 2>/dev/null || true
cd "$ROOT/dbt"
dbt run --target duckdb
dbt test --target duckdb
echo "dbt OK"
