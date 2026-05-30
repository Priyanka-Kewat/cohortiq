"""CohortIQ — landing page.

CohortIQ is an unsupervised cohort-segmentation platform for online
learning. It identifies behavioural archetypes among learners and lets
course administrators reason about each archetype as a unit rather than
about individual students one-by-one.
"""

from __future__ import annotations

import streamlit as st

from src.utils.db import warehouse_ready, warehouse_stats

st.set_page_config(
    page_title="CohortIQ — Learner Segmentation",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🧬 CohortIQ")
st.subheader("Behavioural Cohort Segmentation for Online Learning")
st.caption(
    "Unsupervised analytics platform that clusters learners into "
    "behavioural archetypes — consistent, deadline-driven, exploratory, "
    "disengaged — and surfaces the cohort-level patterns each archetype "
    "produces."
)

if not warehouse_ready():
    st.warning(
        "**Warehouse not built yet.** CohortIQ needs the OULAD dataset "
        "downloaded, cleaned, loaded into DuckDB, and the KMeans segments "
        "computed. Total first-run time is about 3–5 minutes."
    )
    st.markdown("**Option A — locally:** in a terminal at the project root, run")
    st.code("python -m src.etl.run_pipeline", language="bash")

    st.markdown("**Option B — right here:** click the button below.")
    if st.button("🚀 Build warehouse + segments", type="primary"):
        from src.etl import build_warehouse, clean, download_data
        from src.ml import segment_cohort

        progress = st.progress(0.0)
        status = st.empty()
        for i, (label, fn) in enumerate(
            [
                ("Downloading OULAD dataset (~100 MB)", download_data.main),
                ("Cleaning & preprocessing",            clean.main),
                ("Building DuckDB warehouse",           build_warehouse.main),
                ("Running KMeans cohort segmentation",  segment_cohort.main),
            ],
            start=1,
        ):
            status.info(f"Step {i}/4 — {label} …")
            fn()
            progress.progress(i / 4)
        status.success("All stages complete. Reloading …")
        st.rerun()
    st.stop()


stats = warehouse_stats()

a, b, c, d, e = st.columns(5)
a.metric("Learners",       f"{stats['learners']:,}")
b.metric("Presentations",  f"{stats['presentations']:,}")
c.metric("Enrollments",    f"{stats['enrollments']:,}")
d.metric("VLE clicks",     f"{stats['clicks']:,}")
e.metric("Submissions",    f"{stats['submissions']:,}")

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("What CohortIQ does")
    st.markdown(
        """
        Most learning-analytics dashboards either ask **"what is everyone
        doing on average?"** or **"which individual is at risk?"** CohortIQ
        asks the in-between question: **"what kinds of learners do we
        have, and how does each kind behave?"**

        - **🧬 Cluster Profiles** — Behavioural archetypes discovered by
          KMeans on the OULAD engagement profile matrix.
        - **📊 Cohort Overview** — Cluster sizes, outcomes per cluster,
          demographics per cluster.
        - **📚 Course Comparison** — How the same archetype behaves
          differently across modules and presentations.
        - **🔬 Cluster Explorer** — Drill into any cluster, compare two
          clusters side by side, export the membership list.
        - **📝 Recommendations** — Cohort-specific interventions a course
          administrator can act on.
        """
    )

    st.subheader("Pipeline")
    st.markdown(
        """
        | Stage | Tool | Output |
        |---|---|---|
        | Fetch | `requests` + UCI mirror | `data/raw/*.csv` (OULAD) |
        | Clean | `pandas` | `data/processed/*.parquet` |
        | Load | DuckDB `COPY` | `data/warehouse.duckdb` (star schema) |
        | Segment | `scikit-learn` KMeans + PCA | `models/cohort_segments.joblib` |
        | Render | Streamlit + Plotly | this dashboard |
        """
    )

with right:
    st.subheader("Data source")
    st.markdown(
        """
        **Open University Learning Analytics Dataset (OULAD)** — real
        anonymised data: 7 modules, 22 presentations, **32,593 students**,
        ~10 million click interactions.

        Released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
        Source: [analyse.kmi.open.ac.uk/open-dataset](https://analyse.kmi.open.ac.uk/open-dataset)
        """
    )

    st.subheader("Analytical approach")
    st.markdown(
        """
        CohortIQ uses **unsupervised KMeans clustering** on 13
        behavioural-shape features computed across the full course
        window. The number of clusters is selected automatically by
        sweeping K = 2 … 10 and choosing the K that maximises the
        silhouette score.
        """
    )

st.divider()
st.caption(
    "**CohortIQ** • Streamlit + DuckDB + scikit-learn • Open source under MIT."
)
