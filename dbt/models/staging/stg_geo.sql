select
    country_code,
    country_name,
    region,
    subregion,
    capital,
    cast(population as bigint) as population,
    cast(run_date as date) as run_date
from {{ source('raw', 'geo') }}
where country_code is not null
