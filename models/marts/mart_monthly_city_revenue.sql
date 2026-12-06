-- TODO (step 6 of the guide): the table the business actually asked for.
-- Revenue orders only. Month = first day of the month of order_date_ist (a date).
-- City comes from dim_customers.
--
-- Output columns: month, city, orders, net_revenue_inr (rounded to 2 decimals)

select
    cast(null as date)    as month,
    cast(null as varchar) as city,
    0                     as orders,
    0.0                   as net_revenue_inr
where false
