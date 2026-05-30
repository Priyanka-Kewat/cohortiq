"""CohortIQ — landing page (themed)."""

from __future__ import annotations

import streamlit as st

from src.utils import theme
from src.utils.db import warehouse_ready, warehouse_stats

st.set_page_config(
    page_title="CohortIQ — Learner Segmentation",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)
theme.inject()

theme.hero(
    eyebrow="Learner Segmentation Platform",
    title="CohortIQ",
    subtitle=(
        "An unsupervised analytics platform that groups online-learning "
        "students into behavioural archetypes — consistent, deadline-driven, "
        "exploratory, disengaged — and surfaces the cohort-level patterns "
        "each archetype produces."
    ),
    emoji="🧬",
)

# ---------------------------------------------------------- bootstrap
if not warehouse_ready():
    st.warning(
        "**Warehouse not built yet.** The dashboard needs the OULAD dataset "
        "downloaded, cleaned, loaded into DuckDB, and the KMeans segments "
        "computed. About 3–5 minutes on first run."
    )
    st.markdown("**Option A — locally:**")
    st.code("python -m src.etl.run_pipeline", language="bash")

    st.markdown("**Option B — right here:**")
    if st.button("🚀 Build warehouse + segments", type="primary"):
        from src.etl import build_warehouse, clean, download_data
        from src.ml import segment_cohort

        progress = st.progress(0.0)
        status = st.empty()
        steps = [
            ("Downloading OULAD dataset (~100 MB)", download_data.main),
            ("Cleaning & preprocessing",            clean.main),
            ("Building DuckDB warehouse",           build_warehouse.main),
            ("Running KMeans cohort segmentation",  segment_cohort.main),
        ]
        for i, (label, fn) in enumerate(steps, start=1):
            status.info(f"Step {i}/4 — {label} …")
            fn()
            progress.progress(i / 4)
        status.success("All stages complete. Reloading …")
        st.rerun()
    theme.footer()
    st.stop()


# ---------------------------------------------------------- KPI strip
stats = warehouse_stats()


def compact(n: int) -> str:
    """Render large counts compactly so they fit in narrow metric cards."""
    if n is None:
        return "—"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:,}"


theme.section("Platform scale", badge="overview")
a, b, c, d, e = st.columns(5)
a.metric("Learners",       compact(stats["learners"]))
b.metric("Presentations",  f"{stats['presentations']:,}")
c.metric("Enrollments",    compact(stats["enrollments"]))
d.metric("VLE clicks",     compact(stats["clicks"]))
e.metric("Submissions",    compact(stats["submissions"]))

# ---------------------------------------------------------- tabbed orientation
theme.section("What's inside", badge="tour")
tab1, tab2, tab3 = st.tabs(
    ["📑 Dashboard pages", "🧪 Analytical approach", "🏗️ Pipeline"]
)

with tab1:
    st.markdown(
        """
        | Page | Question it answers |
        |---|---|
        | 📊 **Cohort Overview** | How big is each cluster? How do outcomes & demographics break down by cluster? |
        | 🧬 **Cluster Profiles** | What does each archetype look like behaviourally? |
        | 📚 **Course Comparison** | Which clusters concentrate in which modules? |
        | 🔬 **Cluster Explorer** | 2-D PCA scatter, head-to-head compare, CSV export |
        | 📝 **Recommendations** | Cluster-specific interventions an administrator can act on |
        """
    )

with tab2:
    st.markdown(
        """
        CohortIQ uses **unsupervised KMeans clustering** on a 13-feature
        behavioural-shape matrix derived from OULAD:

        - `total_clicks`, `active_days`, `mean_daily_clicks`, `std_daily_clicks`
        - `engagement_span_days`, `first_active_day`, `last_active_day`
        - `clicks_content`, `clicks_social`, `clicks_reference`, `content_types_used`
        - `mean_assessment_score`, `submissions`

        The number of clusters is selected automatically by sweeping
        K = 2…10 and choosing the K that maximises the **silhouette score**
        on a stratified 5,000-row sub-sample. The full population is then
        clustered with that K, and PCA(n=2) is fit alongside for the
        Cluster Explorer scatter plot.
        """
    )

with tab3:
    st.markdown(
        """
        ```
        data/raw/*.csv          (OULAD source — UCI mirror)
                │  src/etl/clean.py
                ▼
        data/processed/*.parquet
                │  src/etl/build_warehouse.py  +  src/warehouse/schema.sql
                ▼
        data/warehouse.duckdb   (star schema + v_student_profiles view)
                │  src/ml/segment_cohort.py
                ▼
        models/cohort_segments.joblib   (scaler + KMeans + PCA + labels)
                │
                ▼
        Home.py + pages/*.py    (Streamlit dashboard, 5 pages)
        ```
        """
    )

theme.footer()
