select
    a.account_id,
    a.name,
    a.username,
    a.email,
    a.city,
    a.company,
    a.post_count,
    a.segment_code,
    a.tier,
    a.run_date
from {{ ref('stg_accounts') }} a
