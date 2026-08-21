select
    segment_code,
    tier,
    min_posts,
    region_focus
from {{ ref('stg_segment_tiers') }}
