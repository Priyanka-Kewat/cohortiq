# 🧬 CohortIQ — Behavioural Cohort Segmentation for Online Learning

CohortIQ is an unsupervised analytics platform for online-learning programmes.
It clusters learners into behavioural archetypes — consistent, deadline-driven,
exploratory, disengaged, sprinter — and lets course administrators reason about
each archetype as a unit rather than individual students one-by-one.

Built with **Streamlit + DuckDB + scikit-learn** on the real-world
[Open University Learning Analytics Dataset (OULAD)](https://analyse.kmi.open.ac.uk/open-dataset):
32,593 students, 22 course presentations, 10M+ click events.

---

## ✨ What CohortIQ does

| Page | Question it answers |
|---|---|
| 📊 **Cohort Overview** | How big is each cluster? How do outcomes and demographics break down by cluster? |
| 🧬 **Cluster Profiles** | What does each archetype look like behaviourally? (radar charts, centroid tables) |
| 📚 **Course Comparison** | Which clusters concentrate in which modules? Where are the pass-rate hotspots? |
| 🔬 **Cluster Explorer** | 2-D PCA scatter, head-to-head cluster comparison, CSV membership export |
| 📝 **Recommendations** | Cluster-specific interventions an administrator can act on this week |

---

## 🧠 Analytical approach

CohortIQ uses **KMeans clustering** on a 13-dimensional behavioural-shape
feature space:

```
total_clicks, active_days, mean_daily_clicks, std_daily_clicks,
engagement_span_days, first_active_day, last_active_day,
clicks_content, clicks_social, clicks_reference, content_types_used,
mean_assessment_score, submissions
```

- Features are computed in the warehouse view `v_student_profiles`
- Standardised with `StandardScaler` (KMeans is distance-based)
- **K is selected automatically** by sweeping K = 2 … 10 and choosing the K
  with the highest silhouette score on a stratified 5k sub-sample
- PCA(n=2) is fit alongside KMeans for the 2-D scatter visualisation

---

## 🏗️ Architecture

```
data/raw/*.csv          (OULAD source)
        │  src/etl/clean.py
        ▼
data/processed/*.parquet
        │  src/etl/build_warehouse.py  +  src/warehouse/schema.sql
        ▼
data/warehouse.duckdb   (star schema + v_student_profiles view)
        │  src/ml/segment_cohort.py
        ▼
models/cohort_segments.joblib   (scaler + KMeans + PCA + assignments)
        │
        ▼
Home.py + pages/*.py    (Streamlit dashboard, 5 pages)
```

---

## 🚀 Quick start (local)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.etl.run_pipeline    # ~3-5 min first time
streamlit run Home.py             # http://localhost:8501
```

---

## ☁️ Free deployment (Streamlit Community Cloud)

1. Push this project to a **public GitHub repo**.
2. Sign in at <https://share.streamlit.io/>.
3. **New app** → pick the repo → set **Main file** to `Home.py` → **Deploy**.
4. On first cold start the OULAD pipeline runs once (~5 min), then the
   dashboard appears. Click **🚀 Build warehouse + segments** if prompted.

---

## 📂 Project layout

```
cohortiq/
├── Home.py                       Landing page
├── pages/
│   ├── 1_📊_Cohort_Overview.py
│   ├── 2_🧬_Cluster_Profiles.py
│   ├── 3_📚_Course_Comparison.py
│   ├── 4_🔬_Cluster_Explorer.py
│   └── 5_📝_Recommendations.py
├── src/
│   ├── etl/
│   │   ├── download_data.py
│   │   ├── clean.py
│   │   ├── build_warehouse.py
│   │   └── run_pipeline.py
│   ├── warehouse/schema.sql      Star schema + v_student_profiles view
│   ├── ml/segment_cohort.py      KMeans cohort segmentation
│   └── utils/                    DuckDB helpers + chart builders
├── data/                         Generated (git-ignored)
├── models/                       Generated (git-ignored)
├── requirements.txt
└── .streamlit/config.toml
```

---

## 📜 License

Code: MIT. Data: OULAD is © The Open University, released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
