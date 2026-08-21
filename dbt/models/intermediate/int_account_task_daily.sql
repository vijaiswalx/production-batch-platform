select
    t.run_date,
    t.account_id,
    count(*) as task_count,
    sum(case when t.completed then 1 else 0 end) as completed_count,
    sum(case when not t.completed then 1 else 0 end) as open_count
from {{ ref('stg_tasks') }} t
group by 1, 2
