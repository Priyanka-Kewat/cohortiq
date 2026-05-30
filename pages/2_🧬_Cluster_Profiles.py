"""Cluster Profiles — behavioural archetype card per cluster (radar + numbers)."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Cluster Profiles", page_icon="🧬", layout="wide")
st.title("🧬 Cluster Profiles")
st.caption("Behavioural fingerprint of each archetype — what makes the clusters "
           "different from one another.")

if not warehouse_ready():
    st.error("Warehouse not built. Run `python -m src.etl.run_pipeline` first.")
    st.stop()

ARTIFACT = Path(__file__).resolve().parents[1] / "models" / "cohort_segments.joblib"
if not ARTIFACT.exists():
    st.error("Segmentation artifact missing. Run `python -m src.ml.segment_cohort`.")
    st.stop()


@st.cache_resource(show_spinner=False)
def load_artifact():
    return joblib.load(ARTIFACT)


art = load_artifact()
features = art["feature_names"]
centroids: pd.DataFrame = art["centroids"]


# A short, human label inferred from the centroid shape. Naming is heuristic
# (it just helps the reader; the underlying clusters are unsupervised).
def archetype_label(row: pd.Series) -> str:
    clicks = row["total_clicks"]
    consistency = row["std_daily_clicks"] / max(row["mean_daily_clicks"], 0.1)
    span = row["engagement_span_days"]
    submissions = row["submissions"]
    if clicks < 100 and submissions <= 1:
        return "Disengaged"
    if span > 200 and consistency < 2.0 and submissions >= 2:
        return "Consistent"
    if consistency > 3.0 and submissions >= 1:
        return "Spiky / deadline-driven"
    if span > 100 and submissions == 0:
        return "Browsing without assessment"
    if span < 60 and clicks > 500:
        return "Sprinter (short, intense)"
    return "Exploratory"


cards = centroids.copy()
cards["archetype"] = cards.apply(archetype_label, axis=1)

# ---------------------------------------------------------- summary table
st.subheader("All clusters at a glance")
display = cards[["cluster", "archetype", "size", "share_pct",
                 "total_clicks", "active_days", "mean_daily_clicks",
                 "submissions", "mean_assessment_score"]].copy()
display.columns = ["#", "Suggested archetype", "Size", "Share %",
                   "Total clicks (μ)", "Active days (μ)",
                   "Daily clicks (μ)", "Submissions (μ)", "Mean score (μ)"]
for col in ["Total clicks (μ)", "Active days (μ)", "Daily clicks (μ)",
            "Submissions (μ)", "Mean score (μ)"]:
    display[col] = display[col].round(1)
st.dataframe(display, hide_index=True, use_container_width=True)

# ---------------------------------------------------------- per-cluster radar
st.subheader("Per-cluster behavioural radar")
st.caption("Each radar shows the cluster centroid, normalised to the population "
           "max so the shape is comparable across clusters.")

# Pick a small, interpretable subset for the radar axes
radar_axes = ["total_clicks", "active_days", "engagement_span_days",
              "clicks_content", "clicks_social", "clicks_reference",
              "submissions", "mean_assessment_score"]
max_vals = centroids[radar_axes].max()

cols = st.columns(2)
for i, (_, row) in enumerate(cards.iterrows()):
    values = [
        (row[col] / max_vals[col]) if max_vals[col] > 0 else 0.0
        for col in radar_axes
    ]
    fig = charts.radar(
        values=values,
        categories=radar_axes,
        name=f"Cluster {int(row['cluster'])}",
        title=f"Cluster {int(row['cluster'])} — {row['archetype']}  "
              f"(n = {int(row['size']):,}, {row['share_pct']:.1f}%)",
    )
    with cols[i % 2]:
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.caption(
    "The archetype names above are heuristic labels added for readability — "
    "the underlying KMeans clusters are discovered without any outcome "
    "label. The numbers in the table are centroid means in the original "
    "(non-standardised) feature space."
)
