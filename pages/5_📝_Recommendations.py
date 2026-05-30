"""Recommendations — coloured cluster cards with actionable next steps."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.utils import theme
from src.utils.db import warehouse_ready

st.set_page_config(page_title="Recommendations", page_icon="📝", layout="wide")
theme.inject()
theme.hero(
    eyebrow="Page 05",
    title="Recommendations",
    subtitle=(
        "From the clusters discovered: a concrete intervention library that "
        "course administrators can act on this week."
    ),
    emoji="📝",
)

if not warehouse_ready():
    st.error("Warehouse not built.")
    st.stop()

ARTIFACT = Path(__file__).resolve().parents[1] / "models" / "cohort_segments.joblib"
if not ARTIFACT.exists():
    st.error("Segmentation artifact missing.")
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


RECOMMENDATIONS = {
    "Disengaged":
        "Trigger personal outreach at day 14 if total clicks stay below the "
        "cohort's 25th percentile. Pair with a brief diagnostic survey to "
        "determine whether the cause is external (work / family) or "
        "course-related.",
    "Consistent":
        "Low intervention cost. Surface advanced or extension material to "
        "these learners so they remain stretched; promote them as peer "
        "mentors for the disengaged cluster.",
    "Spiky / deadline-driven":
        "Schedule micro-reminders one week and 48 hours before each "
        "assessment date. Make the deadline calendar prominent on the LMS "
        "landing.",
    "Browsing without assessment":
        "Investigate whether assessments are visible / reachable in the LMS "
        "path. A non-trivial number of these learners have high engagement "
        "but never submit — often a submission-flow usability issue rather "
        "than disengagement.",
    "Sprinter (short, intense)":
        "Compress key materials into shorter, modular units. Provide a "
        "fast-track schedule option so sprinters can complete on their "
        "natural rhythm.",
    "Exploratory":
        "Make navigation between content types frictionless and offer "
        "'recommended next' prompts so breadth doesn't become aimlessness.",
}

theme.section("Per-cluster intervention library", badge="actions")

for _, row in centroids.iterrows():
    cid = int(row["cluster"])
    name = archetype(row)
    sub = profiles[profiles["cluster"] == cid]
    pass_rate = sub["is_passed"].mean() * 100
    withdraw_rate = sub["is_withdrawn"].mean() * 100
    theme.cluster_card(
        cluster_id=cid,
        archetype=name,
        size=int(row["size"]),
        share_pct=row["share_pct"],
        pass_rate=pass_rate,
        withdraw_rate=withdraw_rate,
        action=RECOMMENDATIONS.get(
            name, "Inspect cluster centroid manually."),
    )

# ---------------------------------------------------------- validation
theme.section("Reconciliation snapshot", badge="validation")

counts = profiles["final_result"].value_counts()
total = profiles.shape[0]
a, b, c, d, e = st.columns(5)
a.metric("Segmented", f"{total:,}")
b.metric("Pass",        f"{int(counts.get('Pass', 0)):,}")
c.metric("Fail",        f"{int(counts.get('Fail', 0)):,}")
d.metric("Withdrawn",   f"{int(counts.get('Withdrawn', 0)):,}")
e.metric("Distinction", f"{int(counts.get('Distinction', 0)):,}")

if int(counts.sum()) == total:
    st.success("✓ Outcome counts reconcile to total segmented learners.")
else:
    st.error("⚠ Mismatch between outcome counts and total segmented learners.")

theme.footer()
