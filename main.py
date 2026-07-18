"""
main.py

End-to-end pipeline:
    1. Load data (Oracle if configured, else CSV demo fallback)
    2. Engineer RFM features (mirrors sql/03_rfm_features.sql)
    3. Determine optimal k and run K-Means clustering
    4. Label segments and compute CLV
    5. Generate plots + a structured markdown report

Run:
    python main.py
"""

import os
import pandas as pd

from src.db_connection import get_raw_tables
from src.feature_engineering import compute_rfm
from src.clustering import find_optimal_k, run_kmeans, label_segments, FEATURES
from src.clv import compute_clv, clv_by_segment
from src.visualize import plot_elbow, plot_rfm_scatter, plot_segment_sizes, plot_clv_by_segment

OUTPUT_DIR = "outputs"


def main(n_clusters: int = 4):
    os.makedirs(os.path.join(OUTPUT_DIR, "plots"), exist_ok=True)

    print("[1/5] Loading data...")
    customers, products, transactions = get_raw_tables()
    print(f"  customers: {len(customers):,} | products: {len(products):,} | transactions: {len(transactions):,}")

    print("[2/5] Engineering RFM features...")
    rfm = compute_rfm(customers, transactions)
    rfm.to_csv(os.path.join(OUTPUT_DIR, "rfm_features.csv"), index=False)

    print("[3/5] Finding optimal k and clustering...")
    from sklearn.preprocessing import StandardScaler
    X_scaled = StandardScaler().fit_transform(rfm[FEATURES])
    elbow_results = find_optimal_k(X_scaled)
    plot_elbow(elbow_results)

    rfm, km, scaler, X_scaled = run_kmeans(rfm, n_clusters=n_clusters)
    rfm = label_segments(rfm)

    print("[4/5] Computing CLV...")
    rfm = compute_clv(rfm)
    summary = clv_by_segment(rfm)
    rfm.to_csv(os.path.join(OUTPUT_DIR, "customer_segments_clv.csv"), index=False)
    summary.to_csv(os.path.join(OUTPUT_DIR, "clv_by_segment.csv"))

    print("[5/5] Generating plots and report...")
    plot_rfm_scatter(rfm)
    plot_segment_sizes(rfm)
    plot_clv_by_segment(summary)

    write_report(rfm, summary)
    print(f"\nDone. See {OUTPUT_DIR}/report.md and {OUTPUT_DIR}/plots/")


def write_report(rfm: pd.DataFrame, summary: pd.DataFrame):
    lines = []
    lines.append("# Customer Segmentation & CLV Analysis — Report\n")
    lines.append(f"**Customers analyzed:** {len(rfm):,}\n")
    lines.append("## Segment Summary\n")
    lines.append(summary.to_markdown())
    lines.append("\n\n## Key Findings\n")

    best = summary.sort_values("total_clv", ascending=False).iloc[0]
    at_risk = summary[summary.index.str.contains("Risk", case=False, na=False)]
    dormant = summary[summary.index.str.contains("Dormant", case=False, na=False)]

    lines.append(
        f"- **{best.name}** customers make up {best['pct_of_customers']}% of the base and drive "
        f"{best['pct_of_total_clv']}% of total projected CLV — the clearest retention priority.\n"
    )
    if not at_risk.empty and at_risk.iloc[0].name != best.name:
        r = at_risk.iloc[0]
        lines.append(
            f"- **At-Risk** customers ({r['customers']:.0f} customers, {r['pct_of_customers']}% of base) "
            f"hold {r['pct_of_total_clv']}% of CLV — a reactivation campaign here has high leverage.\n"
        )
    if not dormant.empty:
        d = dormant.iloc[0]
        lines.append(
            f"- **Dormant** customers ({d['customers']:.0f} customers, {d['pct_of_customers']}% of base) "
            f"account for {d['pct_of_total_clv']}% of CLV — low-cost win-back offers are more efficient "
            f"than heavy discounts here.\n"
        )

    lines.append("\n## Suggested Retention Strategies\n")
    lines.append("| Segment | Strategy |\n|---|---|\n")
    lines.append("| High-Value | Loyalty tiers, early access, dedicated support |\n")
    lines.append("| Loyal / Regular | Cross-sell bundles, referral incentives |\n")
    lines.append("| At-Risk | Personalized win-back discounts, re-engagement emails |\n")
    lines.append("| Dormant | Low-cost reactivation campaigns, sunset unresponsive contacts |\n")

    with open(os.path.join(OUTPUT_DIR, "report.md"), "w") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
