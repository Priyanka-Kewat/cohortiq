"""Course Comparison — themed, tabbed view of cluster distribution by module."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts, theme
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Course Comparison", page_icon="📚", layout="wide")
theme.inject()
theme.hero(
    eyebrow="Page 03",
    title="Course Comparison",
    subtitle=(
        "Where each archetype concentrates across modules and presentations — "
        "the diagnostic view that points at which modules need redesign."
    ),
    emoji="📚",
)

if not warehouse_ready():
    st.error("Warehouse not built. Run `python -m src.etl.run_pipeline` first.")
    st.stop()

ARTIFACT = Path(__file__).resolve().parents[1] / "models" / "cohort_segments.joblib"
if not ARTIFACT.exists():
    st.error("Segmentation artifact missing.")
    st.stop()


@st.cache_resource(show_spinner=False)
def load_artifact():
    return joblib.load(ARTIFACT)


art = load_artifact()
profiles: pd.DataFrame = art["profiles_with_cluster"]

tab1, tab2, tab3 = st.tabs(
    ["📋 Composition", "🌡️ Concentration", "✅ Pass-rate map"]
)

with tab1:
    theme.section("Cluster composition of each course presentation")
    composition = (
        profiles.groupby(["code_module", "code_presentation", "cluster"])
        .size().reset_index(name="n")
    )
    composition["course"] = (
        composition["code_module"] + " / " + composition["code_presentation"]
    )
    composition["cluster_label"] = "Cluster " + composition["cluster"].astype(str)
    st.plotly_chart(
        charts.grouped_bar(composition, x="course", y="n",
                           color="cluster_label",
                           title="Cluster composition by course presentation"),
        use_container_width=True,
    )

with tab2:
    theme.section("Archetype concentration per module (share %)")
    heat = (
        profiles.groupby(["code_module", "cluster"]).size()
        .reset_index(name="n")
    )
    heat["share"] = heat.groupby("code_module")["n"].transform(
        lambda x: x / x.sum() * 100
    )
    heat["cluster_label"] = "Cluster " + heat["cluster"].astype(str)
    st.plotly_chart(
        charts.heatmap(heat, x="cluster_label", y="code_module", z="share",
                       title="Share (%) of each module belonging to each cluster"),
        use_container_width=True,
    )

with tab3:
    theme.section("Pass rate by module × cluster")
    out = (
        profiles.groupby(["code_module", "cluster"])["is_passed"]
        .mean().reset_index()
    )
    out["pass_pct"] = (out["is_passed"] * 100).round(1)
    out["cluster_label"] = "Cluster " + out["cluster"].astype(str)
    st.plotly_chart(
        charts.heatmap(out, x="cluster_label", y="code_module", z="pass_pct",
                       title="Pass rate (%) — module × cluster"),
        use_container_width=True,
    )

theme.footer()
