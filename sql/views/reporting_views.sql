-- Hand-written reporting views (not only dbt)

CREATE OR REPLACE VIEW reporting.v_task_completion AS
SELECT
    run_date,
    account_tier,
    AVG(completion_rate) AS avg_completion_rate,
    SUM(task_count) AS tasks
FROM marts.fct_task_daily
GROUP BY 1, 2;

CREATE OR REPLACE VIEW reporting.v_engagement_by_tier AS
SELECT
    run_date,
    account_tier,
    COUNT(*) AS posts,
    AVG(title_len) AS avg_title_len
FROM marts.fct_engagement_daily
GROUP BY 1, 2;

CREATE OR REPLACE VIEW reporting.v_partner_performance AS
SELECT
    run_date,
    partner_code,
    metric_name,
    metric_value
FROM marts.fct_partner_daily;
