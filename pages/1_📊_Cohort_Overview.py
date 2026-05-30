"""Cohort Overview — cluster sizes, outcomes per cluster, demographic mix."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Cohort Overview", page_icon="📊", layout="wide")
st.title("📊 Cohort Overview")
st.caption("Cluster sizes, outcome mix per cluster, and demographic breakdown.")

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
K = art["k"]
centroids: pd.DataFrame = art["centroids"]
outcome_mix: pd.DataFrame = art["outcome_mix"]
profiles: pd.DataFrame = art["profiles_with_cluster"]

# ----------------------------------------------------------------- KPIs
a, b, c, d = st.columns(4)
a.metric("Number of clusters (K)", K)
a_sil = art["silhouette_per_k"][K]
b.metric("Silhouette score", f"{a_sil:.3f}")
c.metric("Learners segmented", f"{len(profiles):,}")
largest = centroids.loc[centroids["size"].idxmax()]
d.metric("Largest cluster",
         f"#{int(largest['cluster'])}",
         delta=f"{largest['share_pct']:.1f}% of cohort")

st.divider()

# ----------------------------------------------------------------- Cluster size
st.subheader("Cluster sizes")
size_df = centroids[["cluster", "size", "share_pct"]].copy()
size_df["cluster"] = "Cluster " + size_df["cluster"].astype(str)
st.plotly_chart(
    charts.bar(size_df, x="cluster", y="size",
               title="Learners per cluster"),
    use_container_width=True,
)

# ----------------------------------------------------------------- Outcome mix
st.subheader("Outcome mix per cluster")
mix_long = outcome_mix.reset_index().melt(
    id_vars=["cluster"], var_name="outcome", value_name="share"
)
mix_long["cluster"] = "Cluster " + mix_long["cluster"].astype(str)
mix_long["share"] = (mix_long["share"] * 100).round(2)
st.plotly_chart(
    charts.grouped_bar(mix_long, x="cluster", y="share", color="outcome",
                       title="Outcome share (%) within each cluster"),
    use_container_width=True,
)

# ----------------------------------------------------------------- Demographics
st.subheader("Demographic mix per cluster")
demo_choice = st.selectbox(
    "Demographic dimension",
    options=["age_band", "gender", "highest_education", "imd_band",
             "disability", "region"],
    index=0,
)
demo = (
    profiles.groupby(["cluster", demo_choice]).size()
    .reset_index(name="n")
)
demo["cluster_label"] = "Cluster " + demo["cluster"].astype(str)
st.plotly_chart(
    charts.grouped_bar(demo, x="cluster_label", y="n", color=demo_choice,
                       title=f"{demo_choice} composition by cluster"),
    use_container_width=True,
)

st.caption(
    "Each cluster has a distinctive demographic and outcome signature, "
    "which is precisely the property that makes a clustering approach "
    "more administrator-friendly than purely predictive scoring."
)
