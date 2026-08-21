select
    cast(account_id as integer) as account_id,
    name,
    username,
    email,
    city,
    company,
    cast(post_count as integer) as post_count,
    segment_code,
    tier,
    cast(run_date as date) as run_date
from {{ source('raw', 'accounts') }}
