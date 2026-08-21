select
    country_code,
    country_name,
    region,
    subregion,
    capital,
    population
from {{ ref('stg_geo') }}
