-- depends_on: {{ ref('dim_account') }}

select
    as_of_date as run_date,
    count(distinct account_id) as active_accounts,
    sum(post_count) as total_posts,
    sum(case when tier = 'Enterprise' then 1 else 0 end) as enterprise_accounts,
    sum(case when tier = 'Mid-Market' then 1 else 0 end) as midmarket_accounts,
    sum(case when tier = 'SMB' then 1 else 0 end) as smb_accounts
from {{ ref('dim_account') }}
group by 1
