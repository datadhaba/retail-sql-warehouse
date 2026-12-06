"""Generate the raw files for your warehouse.

Every learner gets slightly different data: the seed comes from your GitHub
username, so your numbers are yours. Run:  python data/generate.py --seed <your-github-username>
"""
import argparse, csv, hashlib, random
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT = Path(__file__).parent / "raw"
CITIES = [("Bengaluru", ["Bengaluru", "bengaluru", "Bangalore", "BLR "]),
          ("Mumbai", ["Mumbai", "mumbai", "Bombay"]),
          ("Delhi", ["Delhi", "New Delhi", "delhi "]),
          ("Hyderabad", ["Hyderabad", "hyderabad", "HYD"]),
          ("Chennai", ["Chennai", "Madras", "chennai"]),
          ("Pune", ["Pune", "pune", "Poona"]),
          ("Kolkata", ["Kolkata", "Calcutta"]),
          ("Ahmedabad", ["Ahmedabad", "ahmedabad", "AMD"])]
CATEGORIES = {"Kitchen": ["Pressure cooker", "Tawa", "Masala box", "Steel tiffin", "Chai strainer"],
              "Electronics": ["Earbuds", "Power bank", "Smart watch", "Phone stand", "USB-C cable"],
              "Fashion": ["Kurta", "Saree", "Jutti", "Dupatta", "Cotton shirt"],
              "Home": ["Bedsheet", "Diya set", "Doormat", "Wall clock", "Cushion cover"],
              "Grocery": ["Basmati rice 5kg", "Toor dal 1kg", "Ghee 500ml", "Tea 250g", "Jaggery 1kg"]}
FIRST = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Sneha", "Arjun", "Kavya", "Rahul", "Meera",
         "Karthik", "Divya", "Imran", "Fatima", "Rajesh", "Lakshmi", "Suresh", "Pooja", "Nikhil", "Asha"]
LAST = ["Sharma", "Iyer", "Patel", "Reddy", "Khan", "Nair", "Singh", "Das", "Joshi", "Kulkarni", "Gowda", "Menon"]
STATUSES = ["DELIVERED", "delivered", "Delivered ", "SHIPPED", "shipped", "CANCELLED", "Cancelled", "RETURNED"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", default="datadhaba", help="your GitHub username")
    ap.add_argument("--orders", type=int, default=20000)
    a = ap.parse_args()
    rnd = random.Random(int(hashlib.sha256(a.seed.lower().encode()).hexdigest()[:12], 16))
    OUT.mkdir(parents=True, exist_ok=True)

    customers = []
    for i in range(1, 2001):
        city = rnd.choice(CITIES)
        signup = datetime(2024, 1, 1) + timedelta(days=rnd.randint(0, 500))
        customers.append([i, f"{rnd.choice(FIRST)} {rnd.choice(LAST)}", rnd.choice(city[1]), signup.date().isoformat()])
    write("customers.csv", ["customer_id", "full_name", "city", "signup_date"], customers)

    products, pid = [], 0
    for cat, names in CATEGORIES.items():
        for n in names:
            for size in ("", " (pack of 2)"):
                pid += 1
                products.append([pid, n + size, cat, rnd.randint(99, 4999) * 100])  # price in paise
    write("products.csv", ["product_id", "product_name", "category", "list_price_paise"], products)

    orders, items, item_id = [], [], 0
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    for oid in range(100001, 100001 + a.orders):
        ts = start + timedelta(seconds=rnd.randint(0, 364 * 86400))
        cust = None if rnd.random() < 0.01 else rnd.randint(1, len(customers))
        status = rnd.choice(STATUSES)
        ingested = ts + timedelta(minutes=rnd.randint(1, 90))
        orders.append([oid, "" if cust is None else cust, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), status, ingested.strftime("%Y-%m-%dT%H:%M:%SZ")])
        if rnd.random() < 0.03:  # the same order landed twice; the later copy has the final status
            later = ingested + timedelta(hours=rnd.randint(1, 48))
            orders.append([oid, "" if cust is None else cust, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), rnd.choice(["DELIVERED", "CANCELLED"]), later.strftime("%Y-%m-%dT%H:%M:%SZ")])
        for _ in range(rnd.randint(1, 4)):
            item_id += 1
            p = rnd.choice(products)
            qty = rnd.randint(1, 3)
            price = int(p[3] * rnd.choice([1, 1, 1, 0.9, 0.8]))  # discounts
            items.append([item_id, oid, p[0], qty, price])
            if status.strip().upper() == "DELIVERED" and rnd.random() < 0.04:  # a return line
                item_id += 1
                items.append([item_id, oid, p[0], -1, price])
    rnd.shuffle(orders)
    write("orders.csv", ["order_id", "customer_id", "ordered_at_utc", "status", "_ingested_at"], orders)
    write("order_items.csv", ["order_item_id", "order_id", "product_id", "quantity", "unit_price_paise"], items)
    print(f"seed={a.seed}: {len(customers)} customers, {len(products)} products, {len(orders)} order rows, {len(items)} item rows -> {OUT}")


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


if __name__ == "__main__":
    main()
