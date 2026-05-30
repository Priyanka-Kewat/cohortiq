"""Cluster Profiles — archetype cards + radar grid."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import charts, theme
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Cluster Profiles", page_icon="🧬", layout="wide")
theme.inject()
theme.hero(
    eyebrow="Page 02",
    title="Cluster Profiles",
    subtitle=(
        "The behavioural fingerprint of every archetype. Compare what makes "
        "Cluster 03 different from Cluster 07 at a glance."
    ),
    emoji="🧬",
)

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
centroids: pd.DataFrame = art["centroids"]
profiles: pd.DataFrame = art["profiles_with_cluster"]


def archetype(row: pd.Series) -> str:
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
cards["archetype"] = cards.apply(archetype, axis=1)

# ---------------------------------------------------------- archetype card grid
theme.section("Archetype cards", badge="profiles")

card_cols = st.columns(2)
for i, (_, row) in enumerate(cards.iterrows()):
    cid = int(row["cluster"])
    pass_rate = profiles.loc[profiles["cluster"] == cid, "is_passed"].mean() * 100
    withdraw_rate = profiles.loc[profiles["cluster"] == cid, "is_withdrawn"].mean() * 100
    with card_cols[i % 2]:
        theme.cluster_card(
            cluster_id=cid,
            archetype=row["archetype"],
            size=int(row["size"]),
            share_pct=row["share_pct"],
            pass_rate=pass_rate,
            withdraw_rate=withdraw_rate,
            action=(
                f"Mean total clicks: <strong>{row['total_clicks']:,.0f}</strong> · "
                f"active days: <strong>{row['active_days']:.1f}</strong> · "
                f"submissions: <strong>{row['submissions']:.1f}</strong> · "
                f"mean score: <strong>{row['mean_assessment_score']:.1f}</strong>"
            ),
        )

# ---------------------------------------------------------- radar grid
theme.section("Behavioural radar (centroid normalised to population max)",
              badge="shape")

radar_axes = ["total_clicks", "active_days", "engagement_span_days",
              "clicks_content", "clicks_social", "clicks_reference",
              "submissions", "mean_assessment_score"]
max_vals = centroids[radar_axes].max()

radar_cols = st.columns(2)
for i, (_, row) in enumerate(cards.iterrows()):
    values = [
        (row[col] / max_vals[col]) if max_vals[col] > 0 else 0.0
        for col in radar_axes
    ]
    fig = charts.radar(
        values=values,
        categories=radar_axes,
        name=f"Cluster {int(row['cluster'])}",
        title=(
            f"Cluster {int(row['cluster']):02d} — {row['archetype']}  "
            f"(n = {int(row['size']):,})"
        ),
    )
    with radar_cols[i % 2]:
        st.plotly_chart(fig, use_container_width=True)

# ---------------------------------------------------------- centroid table
with st.expander("📋 Full centroid table (centroid in original feature units)"):
    display = cards[["cluster", "archetype", "size", "share_pct",
                     "total_clicks", "active_days", "mean_daily_clicks",
                     "submissions", "mean_assessment_score"]].copy()
    display.columns = ["#", "Archetype", "Size", "%",
                       "Total clicks (μ)", "Active days (μ)",
                       "Daily clicks (μ)", "Submissions (μ)", "Mean score (μ)"]
    for col in ["Total clicks (μ)", "Active days (μ)", "Daily clicks (μ)",
                "Submissions (μ)", "Mean score (μ)"]:
        display[col] = display[col].round(1)
    st.dataframe(display, hide_index=True, use_container_width=True)

theme.footer()
