-- Example model: read this one first. It shows the pattern every staging model follows:
-- 1) select from the source, 2) cast types, 3) clean text, 4) rename to clear names.

with source as (
    select * from {{ source('raw', 'customers') }}
),

aliases as (
    select * from {{ ref('city_aliases') }}
)

select
    cast(s.customer_id as integer)          as customer_id,
    trim(s.full_name)                       as full_name,
    coalesce(a.city, 'Unknown')             as city,
    cast(s.signup_date as date)             as signup_date
from source s
left join aliases a
    on lower(trim(s.city)) = a.alias
