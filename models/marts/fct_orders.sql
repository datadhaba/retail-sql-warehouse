-- TODO (step 4 of the guide): one row per order, with its money.
-- Build it from stg_orders and stg_order_items.
--   * is_revenue        = status is 'delivered' or 'shipped'
--   * item_lines        = number of lines that are not returns
--   * gross_amount_inr  = sum of non-return lines
--   * returned_amount_inr = sum of return lines, as a positive number
--   * net_amount_inr    = gross - returned when is_revenue, else 0
-- Orders with no lines still appear, with zeros.
--
-- Output columns: order_id, customer_id, ordered_at_utc, order_date_ist, status,
--                 is_revenue, item_lines, gross_amount_inr, returned_amount_inr, net_amount_inr

select
    order_id,
    customer_id,
    ordered_at_utc,
    order_date_ist,
    status
    -- TODO: the money columns
from {{ ref('stg_orders') }}
