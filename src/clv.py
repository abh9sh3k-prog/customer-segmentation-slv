"""
clv.py

Computes a simple historical/predictive Customer Lifetime Value (CLV):

    CLV = avg_order_value * purchase_frequency_per_year * expected_lifespan_years

Also aggregates CLV by segment to quantify the business impact of each
customer group identified by clustering.
"""

import pandas as pd


def compute_clv(rfm: pd.DataFrame, lifespan_years: float = 3.0, min_age_days: int = 90) -> pd.DataFrame:
    """
    min_age_days floors the "relationship age" denominator (first purchase ->
    observation date) at ~one quarter. Without this floor, a customer whose
    single order happened yesterday would be annualized as if they buy 365
    times a year — a classic small-sample blow-up for new/one-time buyers.
    """
    rfm = rfm.copy()

    age_years = (rfm["customer_age_days"].clip(lower=min_age_days) / 365.0)
    purchase_freq_per_year = rfm["frequency"] / age_years

    rfm["purchase_freq_per_year"] = purchase_freq_per_year.round(2)
    rfm["clv"] = (rfm["monetary_avg"] * rfm["purchase_freq_per_year"] * lifespan_years).round(2)
    return rfm


def clv_by_segment(rfm_with_clv: pd.DataFrame) -> pd.DataFrame:
    summary = rfm_with_clv.groupby("segment").agg(
        customers=("customer_id", "count"),
        avg_recency_days=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary_total=("monetary_total", "mean"),
        avg_clv=("clv", "mean"),
        total_clv=("clv", "sum"),
    ).round(2)
    summary["pct_of_customers"] = (summary["customers"] / summary["customers"].sum() * 100).round(1)
    summary["pct_of_total_clv"] = (summary["total_clv"] / summary["total_clv"].sum() * 100).round(1)
    return summary.sort_values("total_clv", ascending=False)
