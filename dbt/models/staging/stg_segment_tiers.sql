select
    segment_code,
    tier,
    cast(min_posts as integer) as min_posts,
    region_focus,
    cast(run_date as date) as run_date
from {{ source('raw', 'segment_tiers') }}
