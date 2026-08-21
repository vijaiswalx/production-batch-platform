select
    metric_id,
    partner_code,
    metric_name,
    cast(metric_value as double) as metric_value,
    cast(run_date as date) as run_date
from {{ source('raw', 'partner_metrics') }}
