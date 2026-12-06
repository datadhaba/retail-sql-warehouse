select
    cast(product_id as integer)              as product_id,
    trim(product_name)                       as product_name,
    trim(category)                           as category,
    cast(list_price_paise as bigint) / 100.0 as list_price_inr
from {{ source('raw', 'products') }}
