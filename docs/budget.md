# Cloud budget note

Local demo uses filesystem + DuckDB (no cloud spend).

When mapping to AWS/GCP:
- Enable billing alerts on the landing bucket / warehouse project
- Example: GCP budget alert at 50% and 90% of monthly cap for `pbp-landing` + BigQuery
- Pipeline SA should not have billing-admin rights
