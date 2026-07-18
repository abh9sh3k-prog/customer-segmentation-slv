"""
clustering.py

Applies K-Means clustering on standardized RFM features to segment
customers into behavioural groups (e.g. high-value, at-risk, dormant).
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

FEATURES = ["recency_days", "frequency", "monetary_total"]


def find_optimal_k(X_scaled, k_range=range(2, 9), random_state=42):
    """Elbow method: returns list of (k, inertia) for plotting."""
    results = []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        km.fit(X_scaled)
        results.append((k, km.inertia_))
    return results


def run_kmeans(rfm: pd.DataFrame, n_clusters: int = 4, random_state: int = 42):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(rfm[FEATURES])

    km = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    rfm = rfm.copy()
    rfm["cluster"] = km.fit_predict(X_scaled)

    return rfm, km, scaler, X_scaled


def label_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    """
    Assigns a human-readable label to each cluster based on its mean
    recency/frequency/monetary profile relative to the other clusters.
    """
    profile = rfm.groupby("cluster")[FEATURES].mean()

    # Rank clusters: low recency + high frequency + high monetary = best
    profile["score"] = (
        profile["monetary_total"].rank() +
        profile["frequency"].rank() -
        profile["recency_days"].rank()
    )
    ordered = profile.sort_values("score", ascending=False).index.tolist()

    n = len(ordered)
    label_map = {}
    names = ["High-Value", "Loyal / Regular", "At-Risk", "Dormant"]
    for i, cluster_id in enumerate(ordered):
        label_map[cluster_id] = names[i] if i < len(names) else f"Segment {i+1}"

    rfm = rfm.copy()
    rfm["segment"] = rfm["cluster"].map(label_map)
    return rfm
