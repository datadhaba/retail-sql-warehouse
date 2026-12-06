-- TODO (step 5 of the guide): one row per customer, plus the "unknown customer" (-1).
--   * Add a row: customer_id -1, full_name 'Unknown customer', city 'Unknown'
--     so orders with no customer still join.
--   * first_order_date   = earliest order_date_ist (any status)
--   * lifetime_orders    = number of revenue orders (is_revenue)
--   * lifetime_value_inr = sum of net_amount_inr
-- Customers with no orders get 0 and a null first_order_date.
--
-- Output columns: customer_id, full_name, city, signup_date,
--                 first_order_date, lifetime_orders, lifetime_value_inr

select
    customer_id,
    full_name,
    city,
    signup_date
    -- TODO
from {{ ref('stg_customers') }}
