{{
  config(
    materialized='incremental',
    unique_key=['run_date', 'post_id'],
    incremental_strategy='delete+insert'
  )
}}

select
    e.run_date,
    e.post_id,
    e.account_id,
    e.title_len,
    e.body_len,
    a.tier as account_tier,
    a.segment_code
from {{ ref('stg_engagement') }} e
left join {{ ref('dim_account') }} a
  on e.account_id = a.account_id
{% if is_incremental() %}
where e.run_date >= (select coalesce(max(run_date), date '1900-01-01') from {{ this }})
{% endif %}
