-- Source vs target reconciliation examples
SELECT 'tasks_raw' AS metric, COUNT(*) AS n FROM raw.tasks
UNION ALL
SELECT 'tasks_stg', COUNT(*) FROM staging.stg_tasks
UNION ALL
SELECT 'engagement_raw', COUNT(*) FROM raw.engagement
UNION ALL
SELECT 'engagement_fct', COUNT(*) FROM marts.fct_engagement_daily;
