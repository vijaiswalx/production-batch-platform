select
    t.run_date,
    t.account_id,
    t.task_count,
    t.completed_count,
    t.open_count,
    case when t.task_count = 0 then 0.0
         else 1.0 * t.completed_count / t.task_count
    end as completion_rate,
    a.tier as account_tier
from {{ ref('int_account_task_daily') }} t
left join {{ ref('dim_account') }} a
  on t.account_id = a.account_id
