-- TODO (step 2 of the guide): clean the orders.
-- The rules are in BRIEF.md. In short:
--   * The same order_id can appear twice. Keep only the copy with the latest _ingested_at.
--   * status comes in mixed case with spaces ("Delivered ", "CANCELLED"). Make it lower case and trimmed.
--   * customer_id can be empty. Keep the order, and use -1 (the "unknown customer").
--   * ordered_at_utc is UTC. Also add order_date_ist: the date in India (Asia/Kolkata).
--
-- Output columns: order_id, customer_id, ordered_at_utc, order_date_ist, status
-- Hint: row_number() over (partition by ... order by ... desc)

select
    cast(order_id as integer)      as order_id,
    cast(null as integer)          as customer_id,     -- TODO
    cast(null as timestamp)        as ordered_at_utc,  -- TODO
    cast(null as date)             as order_date_ist,  -- TODO
    status                                             -- TODO
from {{ source('raw', 'orders') }}
