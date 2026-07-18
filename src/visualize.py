"""
visualize.py

Generates the plots used in the analytical report:
1. Elbow curve for K selection
2. RFM pairplot colored by segment
3. Segment size distribution
4. CLV by segment (bar chart)
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

sns.set_theme(style="whitegrid")
OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs", "plots")


def plot_elbow(elbow_results, path=None):
    ks, inertias = zip(*elbow_results)
    plt.figure(figsize=(7, 5))
    plt.plot(ks, inertias, marker="o")
    plt.xlabel("Number of clusters (k)")
    plt.ylabel("Inertia")
    plt.title("Elbow Method for Optimal k")
    plt.tight_layout()
    plt.savefig(path or os.path.join(OUT_DIR, "elbow_curve.png"), dpi=150)
    plt.close()


def plot_rfm_scatter(rfm: pd.DataFrame, path=None):
    plt.figure(figsize=(8, 6))
    sns.scatterplot(
        data=rfm, x="recency_days", y="monetary_total",
        hue="segment", size="frequency", sizes=(20, 200), alpha=0.7,
    )
    plt.xlabel("Recency (days since last order)")
    plt.ylabel("Monetary Total")
    plt.title("Customer Segments: Recency vs Monetary Value")
    plt.tight_layout()
    plt.savefig(path or os.path.join(OUT_DIR, "rfm_scatter.png"), dpi=150)
    plt.close()


def plot_segment_sizes(rfm: pd.DataFrame, path=None):
    plt.figure(figsize=(6, 5))
    order = rfm["segment"].value_counts().index
    sns.countplot(data=rfm, x="segment", order=order, hue="segment", legend=False, palette="viridis")
    plt.xlabel("Segment")
    plt.ylabel("Number of Customers")
    plt.title("Customer Segment Distribution")
    plt.tight_layout()
    plt.savefig(path or os.path.join(OUT_DIR, "segment_distribution.png"), dpi=150)
    plt.close()


def plot_clv_by_segment(clv_summary: pd.DataFrame, path=None):
    plt.figure(figsize=(7, 5))
    data = clv_summary.reset_index().sort_values("avg_clv", ascending=False)
    sns.barplot(data=data, x="segment", y="avg_clv", hue="segment", legend=False, palette="magma")
    plt.xlabel("Segment")
    plt.ylabel("Average CLV")
    plt.title("Average Customer Lifetime Value by Segment")
    plt.tight_layout()
    plt.savefig(path or os.path.join(OUT_DIR, "clv_by_segment.png"), dpi=150)
    plt.close()
