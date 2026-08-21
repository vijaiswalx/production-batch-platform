select
    run_date,
    account_id,
    event_type,
    event_count
from {{ ref('stg_crm_events') }}
