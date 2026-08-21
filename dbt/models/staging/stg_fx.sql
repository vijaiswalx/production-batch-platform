select
    base_currency,
    quote_currency,
    cast(rate as double) as rate,
    cast(rate_date as date) as rate_date,
    cast(run_date as date) as run_date
from {{ source('raw', 'fx') }}
