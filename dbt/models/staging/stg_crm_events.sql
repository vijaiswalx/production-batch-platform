select
    event_id,
    cast(account_id as integer) as account_id,
    event_type,
    cast(event_count as integer) as event_count,
    cast(run_date as date) as run_date
from {{ source('raw', 'crm_events') }}
