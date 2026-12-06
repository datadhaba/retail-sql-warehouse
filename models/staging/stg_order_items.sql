-- TODO (step 3 of the guide): clean the order lines.
--   * Cast quantity to integer and unit_price_paise to rupees (divide by 100.0).
--   * Add line_amount_inr = quantity * unit_price_inr  (negative for returns).
--   * Add is_return = quantity < 0
--
-- Output columns: order_item_id, order_id, product_id, quantity, unit_price_inr, line_amount_inr, is_return

select
    cast(order_item_id as integer) as order_item_id,
    cast(order_id as integer)      as order_id,
    cast(product_id as integer)    as product_id
    -- TODO: the rest
from {{ source('raw', 'order_items') }}
