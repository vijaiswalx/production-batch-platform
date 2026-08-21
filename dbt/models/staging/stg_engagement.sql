select
    cast(post_id as integer) as post_id,
    cast(account_id as integer) as account_id,
    title,
    body,
    cast(title_len as integer) as title_len,
    cast(body_len as integer) as body_len,
    cast(run_date as date) as run_date
from {{ source('raw', 'engagement') }}
