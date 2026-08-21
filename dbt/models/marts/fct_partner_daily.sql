select
    run_date,
    partner_code,
    metric_name,
    metric_value
from {{ ref('stg_partner_metrics') }}
