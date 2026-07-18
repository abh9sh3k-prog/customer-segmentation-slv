"""
feature_engineering.py

Computes Recency, Frequency, and Monetary (RFM) features per customer.
This mirrors sql/03_rfm_features.sql exactly (same definitions), so results
line up whether the pipeline is fed by the Oracle query or the CSV fallback.
"""

import pandas as pd


def compute_rfm(customers: pd.DataFrame, transactions: pd.DataFrame,
                 as_of: pd.Timestamp = None) -> pd.DataFrame:
    if as_of is None:
        as_of = transactions["order_date"].max() + pd.Timedelta(days=1)

    agg = transactions.groupby("customer_id").agg(
        frequency=("order_id", "count"),
        monetary_total=("order_amount", "sum"),
        monetary_avg=("order_amount", "mean"),
        first_order_date=("order_date", "min"),
        last_order_date=("order_date", "max"),
    ).reset_index()

    agg["recency_days"] = (as_of - agg["last_order_date"]).dt.days
    agg["customer_tenure_days"] = (agg["last_order_date"] - agg["first_order_date"]).dt.days
    # age of the relationship (first purchase -> observation date) — used for
    # annualizing purchase frequency in CLV; distinct from tenure (first->last
    # order gap), which collapses to 0 for one-time buyers and would otherwise
    # blow up the CLV denominator.
    agg["customer_age_days"] = (as_of - agg["first_order_date"]).dt.days
    agg["monetary_avg"] = agg["monetary_avg"].round(2)

    rfm = customers.merge(agg, on="customer_id", how="inner")

    # Quintile scores (1 = worst, 5 = best), matching NTILE(5) in the SQL
    rfm["r_score"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1], duplicates="drop").astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary_total"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]

    cols = ["customer_id", "customer_name", "region", "recency_days", "frequency",
            "monetary_total", "monetary_avg", "customer_tenure_days", "customer_age_days",
            "r_score", "f_score", "m_score", "rfm_score"]
    return rfm[cols]
