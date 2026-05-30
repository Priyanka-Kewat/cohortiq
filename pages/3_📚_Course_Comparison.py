"""Course Comparison — how each archetype behaves across courses & presentations."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Course Comparison", page_icon="📚", layout="wide")
st.title("📚 Course Comparison")
st.caption("Where each archetype is over- or under-represented across modules.")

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
profiles: pd.DataFrame = art["profiles_with_cluster"]

# ----------------------------------------------------------------- composition
st.subheader("Cluster composition of each course presentation")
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

# ----------------------------------------------------------------- module heat
st.subheader("Archetype concentration heat-map")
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

# ----------------------------------------------------------------- outcome by cluster x module
st.subheader("Pass rate by module × cluster")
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

st.caption(
    "The heat-maps tell the administrator which clusters concentrate in "
    "which modules and which combinations are succeeding. Modules with a "
    "high share of the lowest-engagement cluster are candidates for "
    "module-level redesign."
)
