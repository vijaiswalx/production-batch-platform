select
    account_id,
    name,
    username,
    email,
    city,
    company,
    post_count,
    segment_code,
    tier,
    run_date as as_of_date
from {{ ref('int_accounts_enriched') }}
