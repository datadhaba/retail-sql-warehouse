# Retail SQL warehouse

> TODO: one line on what this project does, in your words. Example: "A dbt + DuckDB warehouse that turns messy order exports into one trusted monthly revenue table."

![Data Dhaba check](../../actions/workflows/check.yml/badge.svg)

## The problem

TODO: two or three sentences from [BRIEF.md](BRIEF.md): who asked, and why the numbers didn't match.

## Architecture

```
data/raw/*.csv ──► staging (views)          ──► marts (tables)
                   stg_customers                dim_customers
                   stg_products                 dim_products
                   stg_orders   (dedup, IST)    fct_orders
                   stg_order_items (returns)    mart_monthly_city_revenue
```

TODO: replace or improve this diagram if you change the design.

## Decisions I made

TODO: at least three, with the reason. Interviewers ask about these. For example:
- Why keep orders without a customer instead of dropping them?
- Why convert to IST before taking the date?
- Why are staging models views and marts tables?

## What I'd do next

TODO: one or two things (incremental models, snapshots for customer city changes, a dashboard...).

## Run it

```bash
pip install -r requirements.txt
python data/generate.py --seed <your-github-username>
export DBT_PROFILES_DIR=.
dbt build
pytest -q checks
```

Or open in **GitHub Codespaces** (Code → Codespaces → Create) and run `make all`.

---
Built with [Data Dhaba](https://datadhaba.in): practise data engineering the way companies test it.
