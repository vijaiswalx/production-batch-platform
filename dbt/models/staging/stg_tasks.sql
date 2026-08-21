select
    cast(task_id as integer) as task_id,
    cast(account_id as integer) as account_id,
    title,
    cast(completed as boolean) as completed,
    status_code,
    cast(run_date as date) as run_date
from {{ source('raw', 'tasks') }}
where status_code in ('OPEN', 'DONE')
