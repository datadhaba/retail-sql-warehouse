-- Done for you: products need no extra work.
select product_id, product_name, category, list_price_inr
from {{ ref('stg_products') }}
