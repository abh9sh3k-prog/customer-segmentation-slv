"""
generate_synthetic_data.py

Generates a synthetic multi-table relational dataset that mirrors a typical
Oracle e-commerce schema: CUSTOMERS, PRODUCTS, TRANSACTIONS.

Run this once to populate ./data/*.csv, which are then loaded into Oracle
(see sql/01_schema.sql + sql/02_load_data.sql) or read directly by the
Python pipeline in demo mode (see src/db_connection.py).

Usage:
    python data/generate_synthetic_data.py --customers 5000 --days 730
"""

import argparse
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

fake_first = ["Aarav", "Vivaan", "Aditya", "Ishaan", "Ananya", "Diya", "Kavya",
              "Sara", "Reyansh", "Krishna", "Arjun", "Riya", "Priya", "Rohan",
              "Neha", "Aditi", "Kabir", "Meera", "Zara", "Aryan"]
fake_last = ["Sharma", "Verma", "Gupta", "Iyer", "Nair", "Reddy", "Khan",
             "Chopra", "Mehta", "Joshi", "Kapoor", "Rao", "Das", "Bhatt"]

REGIONS = ["North", "South", "East", "West", "Central"]
CATEGORIES = {
    "Electronics": (1500, 60000),
    "Apparel": (300, 4500),
    "Home & Kitchen": (200, 12000),
    "Books": (150, 1500),
    "Beauty": (100, 3000),
    "Sports": (250, 8000),
}


def gen_customers(n, rng):
    start = datetime(2022, 1, 1)
    rows = []
    for cid in range(1, n + 1):
        join_date = start + timedelta(days=int(rng.integers(0, 900)))
        rows.append({
            "customer_id": cid,
            "customer_name": f"{rng.choice(fake_first)} {rng.choice(fake_last)}",
            "region": rng.choice(REGIONS),
            "signup_date": join_date.date().isoformat(),
        })
    return pd.DataFrame(rows)


def gen_products(rng):
    rows = []
    pid = 1
    for cat, (lo, hi) in CATEGORIES.items():
        for _ in range(rng.integers(15, 30)):
            rows.append({
                "product_id": pid,
                "category": cat,
                "product_name": f"{cat[:3].upper()}-{pid:04d}",
                "unit_price": round(float(rng.uniform(lo, hi)), 2),
            })
            pid += 1
    return pd.DataFrame(rows)


def gen_transactions(customers, products, days, rng):
    """
    Simulates realistic behavioural skew: a small fraction of customers are
    frequent/high-value buyers, most are occasional, and a tail never
    returns after their first purchase (classic RFM long-tail).
    """
    today = datetime(2026, 7, 18)
    window_start = today - timedelta(days=days)

    # behavioural weight per customer (drives frequency + spend)
    weights = rng.pareto(a=1.5, size=len(customers)) + 0.1

    rows = []
    order_id = 1
    for _, cust in customers.iterrows():
        signup = datetime.fromisoformat(cust["signup_date"])
        active_start = max(signup, window_start)
        if active_start >= today:
            continue
        active_days = (today - active_start).days
        w = weights[cust["customer_id"] - 1]
        # expected number of orders scales with weight, capped for realism
        n_orders = int(np.clip(rng.poisson(lam=max(w, 0.05) * 3), 0, 60)
                       if active_days > 30 else rng.poisson(lam=0.5))

        for _ in range(n_orders):
            order_offset = int(rng.integers(0, active_days + 1))
            order_date = active_start + timedelta(days=order_offset)
            prod = products.sample(1, random_state=rng.integers(0, 1_000_000)).iloc[0]
            qty = int(rng.integers(1, 5))
            rows.append({
                "order_id": order_id,
                "customer_id": cust["customer_id"],
                "product_id": prod["product_id"],
                "order_date": order_date.date().isoformat(),
                "quantity": qty,
                "unit_price": prod["unit_price"],
                "order_amount": round(qty * prod["unit_price"], 2),
            })
            order_id += 1
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--customers", type=int, default=5000)
    ap.add_argument("--days", type=int, default=730, help="lookback window in days")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    random.seed(args.seed)

    customers = gen_customers(args.customers, rng)
    products = gen_products(rng)
    transactions = gen_transactions(customers, products, args.days, rng)

    customers.to_csv("data/customers.csv", index=False)
    products.to_csv("data/products.csv", index=False)
    transactions.to_csv("data/transactions.csv", index=False)

    print(f"customers.csv     -> {len(customers):,} rows")
    print(f"products.csv      -> {len(products):,} rows")
    print(f"transactions.csv  -> {len(transactions):,} rows")


if __name__ == "__main__":
    main()
