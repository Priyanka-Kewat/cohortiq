"""Cohort segmentation for CohortIQ.

This is the project's distinguishing analytical layer. Instead of *predicting*
whether an individual student will withdraw, CohortIQ *segments* the learner
population into behavioural archetypes using unsupervised clustering.

Pipeline:
    1. Pull the behaviour-profile feature matrix from the warehouse view
       v_student_profiles.
    2. Standardise the numeric features (KMeans is distance-based and is
       sensitive to feature scale).
    3. Sweep K = 2..10 and pick the K that maximises the silhouette score
       on a stratified sub-sample (silhouette over the full 32k matrix is
       too slow for a one-shot academic project; the sub-sample preserves
       the cluster structure but completes in seconds).
    4. Fit KMeans with the chosen K on the full matrix.
    5. Run PCA(n=2) so the dashboard can show a 2-D scatter of the
       cohort coloured by cluster.
    6. Persist the scaler, KMeans estimator, PCA estimator, chosen K,
       silhouette scores per K, and the assigned label for every student
       so the dashboard can render without re-fitting.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "warehouse.duckdb"
ARTIFACT_DIR = ROOT / "models"
ARTIFACT_PATH = ARTIFACT_DIR / "cohort_segments.joblib"

# Behavioural-shape features (deliberately NOT predictive-of-withdrawal
# features). KMeans should find learner *archetypes*, not risk scores.
FEATURES = [
    "total_clicks",
    "active_days",
    "mean_daily_clicks",
    "std_daily_clicks",
    "engagement_span_days",
    "first_active_day",
    "last_active_day",
    "clicks_content",
    "clicks_social",
    "clicks_reference",
    "content_types_used",
    "mean_assessment_score",
    "submissions",
]

K_RANGE = range(2, 11)        # try K = 2 … 10
RNG = 42
SUBSAMPLE_FOR_SIL = 5_000      # silhouette is O(N²); take 5k stratified sample


# ----------------------------------------------------------------- data

def load_profiles() -> pd.DataFrame:
    if not DB.exists():
        raise SystemExit("Warehouse missing — run src/etl/build_warehouse.py first.")
    con = duckdb.connect(str(DB), read_only=True)
    df = con.execute(
        "SELECT * FROM v_student_profiles "
        "ORDER BY id_student, code_module, code_presentation"
    ).df()
    con.close()
    return df


# ----------------------------------------------------------------- K-sweep

def sweep_k(scaled_features: np.ndarray) -> dict[int, float]:
    rng = np.random.default_rng(RNG)
    idx = rng.choice(len(scaled_features),
                     size=min(SUBSAMPLE_FOR_SIL, len(scaled_features)),
                     replace=False)
    sample = scaled_features[idx]

    scores: dict[int, float] = {}
    for k in K_RANGE:
        km = KMeans(n_clusters=k, n_init=10, random_state=RNG)
        labels = km.fit_predict(sample)
        scores[k] = float(silhouette_score(sample, labels))
        print(f"  K={k}: silhouette = {scores[k]:.4f}")
    return scores


# ----------------------------------------------------------------- main

def main() -> int:
    df = load_profiles()
    print(f"loaded {len(df):,} learner profiles")

    X = df[FEATURES].to_numpy(dtype="float64")

    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    print("\nsweeping K = 2 … 10 (silhouette on 5k sub-sample):")
    sil_scores = sweep_k(Xs)
    best_k = max(sil_scores, key=sil_scores.get)
    print(f"\nselected K = {best_k}  (silhouette = {sil_scores[best_k]:.4f})")

    print(f"fitting KMeans(n_clusters={best_k}) on full population …")
    km = KMeans(n_clusters=best_k, n_init=20, random_state=RNG)
    labels = km.fit_predict(Xs)
    df["cluster"] = labels.astype("int16")

    print("fitting PCA(n=2) for 2-D visualisation …")
    pca = PCA(n_components=2, random_state=RNG)
    coords = pca.fit_transform(Xs)
    df["pc1"] = coords[:, 0]
    df["pc2"] = coords[:, 1]

    # Cluster centroids back-transformed to original feature space so the
    # dashboard can label clusters with interpretable mean profiles.
    centroids_scaled = km.cluster_centers_
    centroids_orig = scaler.inverse_transform(centroids_scaled)
    centroid_df = pd.DataFrame(centroids_orig, columns=FEATURES)
    centroid_df.insert(0, "cluster", range(best_k))
    centroid_df["size"] = pd.Series(labels).value_counts().sort_index().values
    centroid_df["share_pct"] = (centroid_df["size"] / len(df) * 100).round(1)

    # Outcome mix per cluster — useful for the Recommendations page.
    outcome_mix = (
        df.groupby("cluster")["final_result"]
          .value_counts(normalize=True)
          .unstack(fill_value=0.0)
          .round(3)
    )

    print("\ncluster sizes:")
    for _, row in centroid_df.iterrows():
        print(f"  cluster {int(row['cluster'])}: "
              f"n = {int(row['size']):>6,}  "
              f"({row['share_pct']:>4.1f}%)")

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    artifact = {
        "feature_names":  FEATURES,
        "scaler":         scaler,
        "kmeans":         km,
        "pca":            pca,
        "k":              best_k,
        "silhouette_per_k":   sil_scores,
        "labels":         labels,
        "pca_coords":     coords,
        "centroids":      centroid_df,
        "outcome_mix":    outcome_mix,
        "profiles_with_cluster": df,
    }
    joblib.dump(artifact, ARTIFACT_PATH)
    print(f"\nartifact saved → {ARTIFACT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
