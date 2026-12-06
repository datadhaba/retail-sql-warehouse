# Step-by-step guide

About 6 to 10 hours in total. Commit after every step: interviewers like a real commit history, and the check counts it.

## Step 0 · Get set up (15 min)
1. On GitHub, open this template and tap **Use this template → Create a new repository**. Make it **public**, name it `retail-sql-warehouse`.
2. Open it in **Codespaces** (Code → Codespaces → Create), or clone it to your laptop.
3. Run `make setup` then `make data SEED=<your-github-username>`. Look at the four files in `data/raw/`.
4. Read [BRIEF.md](../BRIEF.md) twice. Write down every data problem you can spot yourself before reading section "What's wrong".

## Step 1 · Read the example (20 min)
Open `models/staging/stg_customers.sql`. Every staging model follows the same pattern: source → cast → clean → rename. Run `dbt build` and open the result:
```bash
python -c "import duckdb; print(duckdb.connect('warehouse.duckdb').sql('select city, count(*) from stg_customers group by 1'))"
```

## Step 2 · Clean the orders (1 to 2 h) · `stg_orders.sql`
- Find the duplicates first: `select order_id, count(*) from read_csv_auto('data/raw/orders.csv') group by 1 having count(*) > 1`.
- Keep the latest copy with `row_number()`.
- Convert UTC to India time: `timezone('Asia/Kolkata', ts::timestamptz)`, then cast to date.
- **Interview angle:** "How do you deduplicate?" is asked in almost every DE interview.

## Step 3 · Clean the order lines (30 min) · `stg_order_items.sql`

## Step 4 · The fact table (1 to 2 h) · `fct_orders.sql`
Aggregate the lines per order first, then join to orders. Use `left join` so orders without lines stay. Use `filter (where ...)` for conditional sums.

## Step 5 · The customer dimension (1 h) · `dim_customers.sql`
Add the unknown customer with `union all`. Why does `fct_orders` need it? Look at the `relationships` test in `_marts.yml`.

## Step 6 · The business table (30 min) · `mart_monthly_city_revenue.sql`

## Step 7 · Your own tests (30 min)
Add at least two dbt tests of your own in `_marts.yml`, for example `not_null` on `order_date_ist`, or a singular test in `tests/` that checks `net_amount_inr >= 0` for delivered orders.

## Step 8 · Your README (1 h)
Replace every TODO in `README.md` with your own words. This is what a recruiter reads. Keep it short and specific.

## Step 9 · Ship it
- `make all` locally until everything is green.
- Push. Watch **Actions → Data Dhaba check** turn green.
- Paste your repo link on the project page at datadhaba.in to get your **Verified build** badge.
- Pin the repo on your GitHub profile.

## Stuck?
Read the error from the bottom up. Ask in the Data Dhaba WhatsApp group with your query and the exact error. Pro members get the full solution walkthrough.
