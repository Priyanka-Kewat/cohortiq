"""Cluster Explorer — 2-D PCA scatter, side-by-side cluster compare, member export."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Cluster Explorer", page_icon="🔬", layout="wide")
st.title("🔬 Cluster Explorer")
st.caption("Inspect the 2-D embedding, compare two clusters head-to-head, and "
           "export cluster membership lists.")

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
profiles: pd.DataFrame = art["profiles_with_cluster"].copy()
features = art["feature_names"]
profiles["cluster_label"] = "Cluster " + profiles["cluster"].astype(str)

# ----------------------------------------------------------------- 2-D scatter
st.subheader("PCA projection of the engagement-profile space")
sample = profiles.sample(min(8000, len(profiles)), random_state=42)
st.plotly_chart(
    charts.scatter(sample, x="pc1", y="pc2", color="cluster_label",
                   title="PCA(2) of v_student_profiles  (8k random sample)",
                   hover_data=["id_student", "code_module", "code_presentation",
                               "final_result"]),
    use_container_width=True,
)

st.divider()

# ----------------------------------------------------------------- head-to-head
st.subheader("Head-to-head cluster comparison")
clusters = sorted(profiles["cluster"].unique())
c1, c2 = st.columns(2)
left = c1.selectbox("Left cluster",  clusters, index=0)
right = c2.selectbox("Right cluster", clusters, index=min(1, len(clusters) - 1))

left_df = profiles[profiles["cluster"] == left]
right_df = profiles[profiles["cluster"] == right]


def mean_row(df: pd.DataFrame) -> dict:
    return {
        "Size":               len(df),
        "Pass rate":          f"{df['is_passed'].mean() * 100:.1f}%",
        "Withdrawal rate":    f"{df['is_withdrawn'].mean() * 100:.1f}%",
        "Mean total clicks":  f"{df['total_clicks'].mean():,.0f}",
        "Mean active days":   f"{df['active_days'].mean():.1f}",
        "Mean submissions":   f"{df['submissions'].mean():.2f}",
        "Mean assess. score": f"{df['mean_assessment_score'].mean():.1f}",
    }


metrics_df = pd.DataFrame({
    f"Cluster {left}":  mean_row(left_df),
    f"Cluster {right}": mean_row(right_df),
})
st.dataframe(metrics_df, use_container_width=True)

# ----------------------------------------------------------------- export
st.subheader("Export cluster membership")
chosen = st.selectbox("Cluster to export", clusters, index=0)
chosen_df = profiles[profiles["cluster"] == chosen][
    ["id_student", "code_module", "code_presentation",
     "final_result", "total_clicks", "active_days",
     "submissions", "mean_assessment_score"]
]
st.caption(f"Cluster {chosen} contains **{len(chosen_df):,}** learner-rows.")

csv = chosen_df.to_csv(index=False).encode("utf-8")
st.download_button(
    f"Download cluster {chosen} membership (CSV)",
    csv,
    file_name=f"cohortiq_cluster_{chosen}_members.csv",
    mime="text/csv",
)

with st.expander("Preview first 100 rows"):
    st.dataframe(chosen_df.head(100), hide_index=True, use_container_width=True)
