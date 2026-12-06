# Ticket DD-101: Monthly revenue by city

**From:** Head of Growth, an online home-and-kitchen store selling across India
**Priority:** High, the board review is in two weeks

> Every month I get a different revenue number from finance, from the ops dashboard and from the marketing sheet. I need **one** table I can trust: net revenue per month, per city. And a customer table so we can see who our best customers are.

## What you have

The order system exports four files every night (`data/raw/`):

| File | What it holds |
|---|---|
| `customers.csv` | customer_id, full_name, city, signup_date |
| `products.csv` | product_id, product_name, category, list_price_paise |
| `orders.csv` | order_id, customer_id, ordered_at_utc, status, _ingested_at |
| `order_items.csv` | order_item_id, order_id, product_id, quantity, unit_price_paise |

## What's wrong with the data (this is the real job)

1. **Duplicate orders.** The export sometimes sends the same order twice. The copy with the **latest `_ingested_at`** has the final status.
2. **Messy status.** `"Delivered "`, `"DELIVERED"`, `"delivered"` are the same thing. Lower-case and trim.
3. **Messy cities.** Bangalore, BLR and bengaluru are all Bengaluru. Use the `city_aliases` seed.
4. **Missing customers.** About 1% of orders have no customer_id. Don't drop them: they are real money. Point them at customer `-1`, "Unknown customer".
5. **Time zones.** Timestamps are UTC. The business works in **India time**: an order at 20:00 UTC on 31 March is a **1 April** order.
6. **Money in paise.** Prices are integers in paise. Report in rupees.
7. **Returns.** A line with a negative quantity is a returned item.

## Business rules

- **Revenue orders** are `delivered` or `shipped`. `cancelled` and `returned` orders earn nothing.
- **Net amount** = items sold minus items returned, for revenue orders. 0 otherwise.

## Deliverables

| Table | Grain |
|---|---|
| `fct_orders` | one row per order |
| `dim_customers` | one row per customer, plus `-1` |
| `dim_products` | one row per product (done for you) |
| `mart_monthly_city_revenue` | one row per month (IST) and city |

**Done means:** `dbt build` is green, the GitHub check is green, and your README explains your design in your own words.
