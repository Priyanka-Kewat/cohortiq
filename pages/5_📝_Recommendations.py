"""Recommendations — cluster-specific interventions a course administrator can act on."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils.db import warehouse_ready

st.set_page_config(page_title="Recommendations", page_icon="📝", layout="wide")
st.title("📝 Recommendations")
st.caption("From the clusters discovered, what should an administrator actually do?")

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

# ---------------------------------------------------------- helpers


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


def recommendation_for(name: str) -> str:
    library = {
        "Disengaged": (
            "Trigger a personal outreach at day 14 if total clicks stay "
            "below the cohort's 25th percentile. Pair the outreach with a "
            "brief diagnostic survey to determine whether the cause is "
            "external (work / family) or course-related."
        ),
        "Consistent": (
            "Low intervention cost. Surface advanced or extension "
            "material to these learners so they remain stretched; promote "
            "them as peer mentors for the disengaged cluster."
        ),
        "Spiky / deadline-driven": (
            "Schedule micro-reminders one week and 48 hours before each "
            "assessment date. These learners respond well to deadlines; "
            "make the deadline calendar prominent on the LMS landing."
        ),
        "Browsing without assessment": (
            "Investigate whether assessments are visible / reachable in "
            "the LMS path. A non-trivial number of these learners have "
            "high engagement but never submit — this often indicates a "
            "submission-flow usability issue rather than disengagement."
        ),
        "Sprinter (short, intense)": (
            "Compress key learning materials into shorter, modular units "
            "so sprinters can complete the course on their natural rhythm. "
            "Provide a fast-track schedule option."
        ),
        "Exploratory": (
            "These learners spread their engagement across many content "
            "types. Make navigation paths between content types frictionless, "
            "and offer 'recommended next' prompts so the breadth doesn't "
            "become aimless."
        ),
    }
    return library.get(name, "Inspect cluster centroid manually.")


# ---------------------------------------------------------- render
st.subheader("Per-cluster recommendation library")

for _, row in centroids.iterrows():
    name = archetype(row)
    pass_rate = profiles.loc[
        profiles["cluster"] == row["cluster"], "is_passed"
    ].mean() * 100
    withdraw_rate = profiles.loc[
        profiles["cluster"] == row["cluster"], "is_withdrawn"
    ].mean() * 100
    with st.container(border=True):
        c1, c2 = st.columns([3, 1])
        c1.markdown(f"### Cluster {int(row['cluster'])} — *{name}*")
        c1.markdown(
            f"**Size:** {int(row['size']):,} learners "
            f"({row['share_pct']:.1f}% of cohort) &nbsp;•&nbsp; "
            f"**Pass rate:** {pass_rate:.1f}% &nbsp;•&nbsp; "
            f"**Withdrawal rate:** {withdraw_rate:.1f}%"
        )
        c1.markdown(f"**Recommended action.** {recommendation_for(name)}")
        c2.metric("Pass %",       f"{pass_rate:.0f}%")
        c2.metric("Withdraw %",   f"{withdraw_rate:.0f}%",
                  delta_color="inverse")

st.divider()

# ---------------------------------------------------------- validation
st.subheader("Validation snapshot")
val = profiles.shape[0]
counts = profiles["final_result"].value_counts()
st.markdown(
    f"- Total learner-rows segmented: **{val:,}**  \n"
    f"- Pass: **{int(counts.get('Pass', 0)):,}** &nbsp;•&nbsp; "
    f"Fail: **{int(counts.get('Fail', 0)):,}** &nbsp;•&nbsp; "
    f"Withdrawn: **{int(counts.get('Withdrawn', 0)):,}** &nbsp;•&nbsp; "
    f"Distinction: **{int(counts.get('Distinction', 0)):,}**  \n"
    f"- Sum reconciles to total: "
    f"**{int(counts.sum()) == val}**"
)
