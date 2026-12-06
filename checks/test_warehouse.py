"""The checks GitHub runs on every push. When they all pass, your build is verified.

They rebuild the expected answers straight from the raw files with pandas, then
compare them with the tables your dbt models built in warehouse.duckdb.
Run locally:  pytest -q checks
"""
from pathlib import Path

import duckdb
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB = ROOT / "warehouse.duckdb"


@pytest.fixture(scope="session")
def con():
    if not DB.exists():
        pytest.fail("warehouse.duckdb not found. Run `make build` (or `dbt build`) first.")
    c = duckdb.connect(str(DB), read_only=True)
    yield c
    c.close()


@pytest.fixture(scope="session")
def expected():
    orders = pd.read_csv(RAW / "orders.csv", dtype=str, keep_default_na=False)
    orders["_ing"] = pd.to_datetime(orders["_ingested_at"], utc=True)
    orders = orders.sort_values("_ing").drop_duplicates("order_id", keep="last")
    orders["order_id"] = orders["order_id"].astype(int)
    orders["customer_id"] = orders["customer_id"].replace("", "-1").astype(int)
    orders["status"] = orders["status"].str.strip().str.lower()
    orders["order_date_ist"] = pd.to_datetime(orders["ordered_at_utc"], utc=True).dt.tz_convert("Asia/Kolkata").dt.date
    orders["is_revenue"] = orders["status"].isin(["delivered", "shipped"])

    items = pd.read_csv(RAW / "order_items.csv")
    items["amt"] = items["quantity"] * items["unit_price_paise"] / 100.0
    gross = items[items.quantity > 0].groupby("order_id")["amt"].sum()
    ret = -items[items.quantity < 0].groupby("order_id")["amt"].sum()
    orders = orders.set_index("order_id")
    orders["gross"] = gross.reindex(orders.index).fillna(0)
    orders["returned"] = ret.reindex(orders.index).fillna(0)
    orders["net"] = (orders["gross"] - orders["returned"]).where(orders["is_revenue"], 0.0)
    return orders


def table(con, name):
    try:
        return con.execute(f"select * from {name}").df()
    except duckdb.Error as e:
        pytest.fail(f"Could not read {name}: {e}")


def test_orders_are_deduplicated(con, expected):
    fct = table(con, "fct_orders")
    assert fct["order_id"].is_unique, "fct_orders has duplicate order_id: keep only the latest copy of each order"
    assert len(fct) == len(expected), f"fct_orders should have {len(expected)} orders, it has {len(fct)}"


def test_latest_status_wins(con, expected):
    fct = table(con, "fct_orders").set_index("order_id")
    assert fct["status"].notna().all(), "status is empty: clean it in stg_orders"
    wrong = (fct["status"] != expected["status"].reindex(fct.index)).sum()
    assert wrong == 0, f"{wrong} orders have the wrong status. Lower-case and trim it, and keep the copy with the latest _ingested_at."


def test_unknown_customer(con, expected):
    fct = table(con, "fct_orders")
    assert fct["customer_id"].notna().all(), "customer_id is null for some orders: use -1 for the unknown customer"
    dim = table(con, "dim_customers")
    assert (dim["customer_id"] == -1).sum() == 1, "dim_customers needs exactly one 'Unknown customer' row with customer_id -1"


def test_ist_dates(con, expected):
    fct = table(con, "fct_orders").set_index("order_id")
    got = pd.to_datetime(fct["order_date_ist"]).dt.date
    wrong = (got != expected["order_date_ist"].reindex(fct.index)).sum()
    assert wrong == 0, f"{wrong} orders have the wrong order_date_ist. Convert UTC to Asia/Kolkata before taking the date."


def test_order_money(con, expected):
    fct = table(con, "fct_orders").set_index("order_id")
    for col, exp in [("gross_amount_inr", "gross"), ("returned_amount_inr", "returned"), ("net_amount_inr", "net")]:
        assert col in fct.columns, f"fct_orders is missing {col}"
        diff = (fct[col].astype(float) - expected[exp].reindex(fct.index)).abs()
        assert (diff < 0.01).all(), f"{(diff >= 0.01).sum()} orders have the wrong {col}"


def test_customer_lifetime_value(con, expected):
    dim = table(con, "dim_customers").set_index("customer_id")
    for col in ("lifetime_orders", "lifetime_value_inr"):
        assert col in dim.columns, f"dim_customers is missing {col}"
    rev = expected[expected.is_revenue]
    exp_val = rev.groupby("customer_id")["net"].sum().reindex(dim.index).fillna(0)
    exp_cnt = rev.groupby("customer_id").size().reindex(dim.index).fillna(0)
    assert ((dim["lifetime_value_inr"].astype(float) - exp_val).abs() < 0.01).all(), "lifetime_value_inr is wrong for some customers"
    assert (dim["lifetime_orders"].astype(int) == exp_cnt.astype(int)).all(), "lifetime_orders is wrong for some customers"


def test_monthly_city_revenue(con, expected):
    mart = table(con, "mart_monthly_city_revenue")
    assert len(mart) > 0, "mart_monthly_city_revenue is empty"
    cities = table(con, "dim_customers").set_index("customer_id")["city"]
    rev = expected[expected.is_revenue].copy()
    rev["city"] = rev["customer_id"].map(cities)
    rev["month"] = pd.to_datetime(rev["order_date_ist"]).dt.to_period("M").dt.to_timestamp().dt.date
    exp = rev.groupby(["month", "city"]).agg(orders=("net", "size"), net=("net", "sum")).reset_index()
    mart["month"] = pd.to_datetime(mart["month"]).dt.date
    m = exp.merge(mart, on=["month", "city"], how="outer", indicator=True)
    assert (m["_merge"] == "both").all(), "mart_monthly_city_revenue has missing or extra (month, city) rows"
    assert (m["orders_x"] == m["orders_y"]).all(), "order counts per month and city are wrong"
    assert ((m["net"] - m["net_revenue_inr"].astype(float)).abs() < 0.05).all(), "net_revenue_inr per month and city is wrong"


def test_cities_are_clean(con):
    dim = table(con, "dim_customers")
    bad = sorted(set(dim["city"]) - {"Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad", "Unknown"})
    assert not bad, f"Unclean city names left: {bad}"


def test_readme_is_yours():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "TODO" not in text, "README.md still has TODO markers: write your own design notes (step 8 of the guide)"
