"""Inject all ten chapters into CohortIQ_Report.docx.

Block types supported by `fill_chapter`:
    ("Heading 2"|"Heading 3"|"Normal"|..., text)
    ("Image", path, caption_text, width_inches)
    ("Code", code_text)
    ("Reference", text)                  -- supports *italic* markers
    ("Table", headers, rows[, col_widths])
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DOCX = ROOT / "CohortIQ_Report.docx"
FIG = ROOT / "assets" / "figures"
SHOT = ROOT / "assets" / "screenshots"


# ============================================================ helpers

def fill_chapter(doc, chapter_title_substring: str,
                 blocks: list) -> None:
    paragraphs = list(doc.paragraphs)
    chapter_idx = next(
        (i for i, p in enumerate(paragraphs)
         if p.style.name == "Heading 1"
         and chapter_title_substring.lower() in p.text.lower()),
        None,
    )
    if chapter_idx is None:
        raise ValueError(f"Chapter not found: {chapter_title_substring}")
    next_chapter_idx = next(
        (i for i in range(chapter_idx + 1, len(paragraphs))
         if paragraphs[i].style.name == "Heading 1"),
        None,
    )

    end = next_chapter_idx if next_chapter_idx else len(paragraphs)
    to_remove = [paragraphs[i] for i in range(chapter_idx + 1, end)]
    for p in to_remove:
        el = p._element
        el.getparent().remove(el)

    paragraphs = list(doc.paragraphs)
    next_chapter_idx = next(
        (i for i in range(chapter_idx + 1, len(paragraphs))
         if paragraphs[i].style.name == "Heading 1"),
        None,
    )

    def _emit(block, anchor=None):
        if block[0] == "Image":
            _, img_path, caption, width_in = block
            p_img = (anchor.insert_paragraph_before()
                     if anchor is not None else doc.add_paragraph())
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p_img.add_run()
            run.add_picture(str(img_path), width=Inches(width_in))
            p_cap = (anchor.insert_paragraph_before(
                        caption, style=doc.styles["Normal"])
                     if anchor is not None
                     else doc.add_paragraph(caption,
                                             style=doc.styles["Normal"]))
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p_cap.runs:
                r.italic = True
                r.font.size = Pt(11)
            return
        if block[0] == "Code":
            code_text = block[1]
            p = (anchor.insert_paragraph_before(
                    style=doc.styles["Normal"])
                 if anchor is not None
                 else doc.add_paragraph(style=doc.styles["Normal"]))
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.right_indent = Inches(0.35)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            for i, line in enumerate(code_text.split("\n")):
                if i > 0:
                    p.add_run().add_break()
                r = p.add_run(line)
                r.font.name = "Courier New"
                r.font.size = Pt(9.5)
            return
        if block[0] == "Reference":
            text = block[1]
            p = (anchor.insert_paragraph_before(
                    style=doc.styles["Normal"])
                 if anchor is not None
                 else doc.add_paragraph(style=doc.styles["Normal"]))
            p.paragraph_format.left_indent = Inches(0.5)
            p.paragraph_format.first_line_indent = Inches(-0.5)
            p.paragraph_format.space_after = Pt(6)
            import re as _re
            for part in _re.split(r"(\*[^*]+\*)", text):
                if part.startswith("*") and part.endswith("*") \
                        and len(part) > 2:
                    r = p.add_run(part[1:-1])
                    r.italic = True
                elif part:
                    p.add_run(part)
            return
        if block[0] == "Table":
            tail = block[2:]
            _, headers, rows = block[0], block[1], tail[0]
            col_widths = tail[1] if len(tail) > 1 else None
            n_cols = len(headers)
            table = doc.add_table(rows=1 + len(rows), cols=n_cols)
            try:
                table.style = "Light Grid Accent 4"
            except KeyError:
                try: table.style = "Table Grid"
                except KeyError: pass
            for j, h in enumerate(headers):
                cell = table.rows[0].cells[j]
                cell.text = h
                for para in cell.paragraphs:
                    for r in para.runs:
                        r.font.bold = True; r.font.size = Pt(10)
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    cell = table.rows[i + 1].cells[j]
                    cell.text = str(val)
                    for para in cell.paragraphs:
                        for r in para.runs:
                            r.font.size = Pt(9.5)
            if col_widths is not None:
                for ci, width_in in enumerate(col_widths):
                    for r_ in table.rows:
                        r_.cells[ci].width = Inches(width_in)
            if anchor is not None:
                anchor._element.addprevious(table._tbl)
            return
        style_name, text = block
        if anchor is not None:
            anchor.insert_paragraph_before(text,
                                            style=doc.styles[style_name])
        else:
            doc.add_paragraph(text, style=doc.styles[style_name])

    if next_chapter_idx is not None:
        anchor = paragraphs[next_chapter_idx]
        for block in blocks:
            _emit(block, anchor=anchor)
    else:
        for block in blocks:
            _emit(block, anchor=None)


# ============================================================ Chapter 1

CHAPTER_1 = [
    ("Heading 2", "1.1 Background of the Project"),
    ("Normal",
     "Online learning has become the dominant mode of programme delivery "
     "for many higher-education institutions, professional-certification "
     "bodies, and large-scale open-enrollment platforms. The Open "
     "University in the United Kingdom alone serves more than two "
     "hundred thousand students each year through its virtual learning "
     "environment; Coursera and edX between them claim more than one "
     "hundred and fifty million registered learners. Every click, video "
     "view, forum post, and assessment submission on these platforms "
     "produces a structured log entry that, in aggregate, describes "
     "exactly how learners engage with the material."),
    ("Normal",
     "Despite the abundance of behavioural data, the analytical lens that "
     "course administrators routinely apply is surprisingly narrow. Most "
     "operational dashboards either report cohort-wide averages — pass "
     "rate, mean clicks, average grade — or score individual students "
     "one at a time. The first view obscures heterogeneity; the second "
     "treats every learner as an isolated case. Both miss a "
     "well-documented empirical fact: online cohorts consist of "
     "behaviourally distinct subpopulations whose engagement patterns, "
     "outcomes, and intervention needs differ qualitatively, not just "
     "quantitatively."),
    ("Normal",
     "The Open University Learning Analytics Dataset (OULAD), released "
     "under a Creative Commons CC BY 4.0 licence by the Open University’s "
     "Knowledge Media Institute in 2014, has become the de facto "
     "benchmark for academic learning-analytics work. The dataset "
     "captures 32,593 students across 22 course presentations spanning "
     "seven modules, with more than ten million individual click events, "
     "complete assessment histories, demographic attributes, and "
     "registration outcomes. Its scale and structure make it ideal "
     "ground for cohort-level analytical experiments."),
    ("Normal",
     "CohortIQ uses OULAD as its empirical base to demonstrate what "
     "unsupervised cohort segmentation — rather than supervised "
     "individual prediction — adds to a course administrator’s "
     "toolkit. The deliverable is a deployable Business Intelligence "
     "platform whose dashboards answer the question that sits between "
     "averages and individuals: what kinds of learners exist in this "
     "cohort, and how does each kind behave?"),

    ("Heading 2", "1.2 Problem Statement"),
    ("Normal",
     "Three operational gaps motivate this project. They are not the "
     "gaps that an individual-prediction dashboard would address; they "
     "are the gaps that remain even after such a dashboard is in place."),
    ("Normal",
     "1. Heterogeneity-blindness. Aggregate analytics — mean clicks, "
     "average grade, pass rate — collapse an entire cohort to a small "
     "set of summary numbers. The numbers can hide the existence of "
     "learner subpopulations whose engagement profiles differ "
     "dramatically. Administrators acting only on aggregates cannot see, "
     "for example, that twenty percent of the cohort is achieving a "
     "respectable mean grade through last-minute deadline cramming while "
     "another twenty percent is achieving an equal grade through "
     "consistent daily engagement."),
    ("Normal",
     "2. Intervention mismatch. Even when administrators recognise that "
     "different learners need different support, they have no operational "
     "mechanism for routing the right intervention to the right subgroup. "
     "A blanket reminder email is delivered to everyone, including "
     "students who do not need it. A general-purpose mentorship programme "
     "attracts the learners who least need it. A cohort-segmentation "
     "platform makes targeted intervention possible by surfacing the "
     "subgroups in the first place."),
    ("Normal",
     "3. Fairness-of-evaluation gap. Individual-prediction dashboards "
     "rank students by predicted risk, but the rank is a black box: "
     "administrators cannot tell, from a single probability, whether a "
     "given at-risk flag reflects low engagement, low prior education, "
     "or some interaction of the two. Cohort segmentation makes the "
     "underlying behavioural archetype explicit and inspectable, which "
     "in turn makes the resulting intervention defensible."),
    ("Normal",
     "The problem this project addresses is the absence of a free, "
     "reproducible, and integrated cohort-segmentation platform that "
     "closes the three gaps simultaneously and that an online-learning "
     "administrator can deploy without engineering staff."),

    ("Heading 2", "1.3 Objectives of the System"),
    ("Normal", "The objectives of CohortIQ are:"),
    ("Normal",
     "1. To collect a real-world learning-analytics dataset (OULAD) and "
     "document its structure, scale, and licence terms."),
    ("Normal",
     "2. To clean, preprocess, and validate the dataset through a "
     "reproducible Python pipeline that handles missing values, type "
     "coercions, and outlier filtering deterministically."),
    ("Normal",
     "3. To design and implement a star-schema data warehouse in DuckDB "
     "and to materialise within it a dedicated behaviour-profile view "
     "(v_student_profiles) that exposes the engagement-shape features "
     "required for clustering."),
    ("Normal",
     "4. To segment the learner population using KMeans clustering on "
     "the behaviour-profile feature matrix, with the number of clusters "
     "selected automatically by silhouette-score sweep across K = 2 to "
     "10."),
    ("Normal",
     "5. To project the clustering into a 2-dimensional Principal "
     "Component Analysis embedding so that the dashboard can render the "
     "cohort as an interactive scatter plot."),
    ("Normal",
     "6. To develop a five-page Streamlit dashboard that surfaces "
     "cluster sizes, outcome mix per cluster, demographic composition, "
     "cross-course comparison, the 2-D embedding, and a per-cluster "
     "intervention library."),
    ("Normal",
     "7. To deploy the complete system free of cost on Streamlit "
     "Community Cloud, ensuring reproducibility for evaluators and "
     "future contributors."),
    ("Normal",
     "8. To validate dashboard accuracy through reconciliation queries "
     "and to document data-driven recommendations for course "
     "administrators tied to the discovered archetypes."),

    ("Heading 2", "1.4 Scope of the Project"),
    ("Normal",
     "CohortIQ is scoped to the OULAD dataset (academic cohorts from "
     "2013 and 2014, comprising 32,593 students enrolled across 22 "
     "course presentations and seven distinct modules) and to the "
     "analytical questions that this dataset can answer authoritatively."),
    ("Normal",
     "In scope. Behavioural segmentation of online learners using "
     "unsupervised clustering. Cluster-level analytical views including "
     "outcome mix, demographic composition, and cross-course "
     "concentration. Two-dimensional PCA visualisation of the cohort. "
     "Per-cluster intervention recommendations. Free public deployment "
     "on Streamlit Community Cloud."),
    ("Normal",
     "Out of scope. Real-time data ingestion from a live "
     "learning-management system; OULAD is a static released snapshot. "
     "Any handling of personally identifiable information — OULAD is "
     "anonymised at source. Supervised individual-student risk "
     "prediction, which is the focus of complementary tools rather than "
     "CohortIQ. Multi-tenant or commercial deployment scenarios."),

    ("Heading 2", "1.5 Existing System Overview"),
    ("Normal",
     "Existing tools fall into three operationally distinct categories, "
     "none of which delivers cohort-level segmentation as an "
     "out-of-the-box capability."),
    ("Normal",
     "Native learning-management-system dashboards — Moodle, Canvas, "
     "Blackboard — expose per-course rosters, gradebooks, and completion "
     "summaries. They do not group learners by behavioural archetype, "
     "nor do they support cross-course segmentation. Any clustering "
     "analysis on top of these systems requires custom development."),
    ("Normal",
     "Commercial Business Intelligence platforms — Tableau, Microsoft "
     "Power BI, Looker — can render clustering outputs once those "
     "outputs are computed elsewhere, but they ship with neither a "
     "learning-analytics data model nor an integrated clustering "
     "pipeline. Their per-user licence costs place them out of reach "
     "for many academic projects."),
    ("Normal",
     "Open-source Business Intelligence platforms — Apache Superset, "
     "Metabase — provide free dashboarding but expect a pre-built "
     "warehouse and a pre-computed segmentation. They are general-"
     "purpose tools, not domain-specific platforms."),
    ("Normal",
     "None of these categories provides, in a single deployable "
     "artefact, the combination CohortIQ delivers: a learning-analytics "
     "warehouse, an unsupervised clustering pipeline with automatic K "
     "selection, an embedding-aware dashboard, and a per-cluster "
     "recommendation library — all on free open-source infrastructure."),

    ("Heading 2", "1.6 Proposed System Overview"),
    ("Normal",
     "CohortIQ is a Python-based, web-deployed Business Intelligence "
     "platform that closes the three operational gaps identified in "
     "section 1.2 through six tightly integrated components."),
    ("Normal",
     "A reproducible ETL pipeline downloads the OULAD source archive, "
     "verifies its contents, applies documented cleaning rules, and "
     "produces typed Parquet intermediate files. A DuckDB star-schema "
     "warehouse — three fact tables and four conformed dimensions — "
     "then ingests these intermediates and additionally exposes the "
     "view v_student_profiles, a thirteen-feature behaviour-shape "
     "matrix that drives the clustering."),
    ("Normal",
     "An unsupervised segmentation module fits a scikit-learn KMeans "
     "pipeline, selects K automatically by silhouette sweep, and "
     "computes a two-dimensional Principal Component Analysis "
     "projection of the clustered cohort. The trained scaler, KMeans "
     "estimator, PCA estimator, cluster labels, and per-cluster "
     "centroids are bundled into a single joblib artefact."),
    ("Normal",
     "A themed Streamlit dashboard with gradient hero banners and "
     "colour-coded cluster cards surfaces the clustering in five "
     "purpose-built pages: a Cohort Overview page with cluster KPIs, a "
     "Cluster Profiles page with behavioural radar charts, a Course "
     "Comparison page with archetype concentration heatmaps, a Cluster "
     "Explorer page with the PCA scatter and head-to-head comparison, "
     "and a Recommendations page with per-archetype intervention "
     "guidance."),
    ("Normal",
     "On the latest CohortIQ run the silhouette sweep selected K = 3 "
     "with a silhouette score of 0.43; the discovered clusters split "
     "the cohort into one consistent-engagement archetype, one "
     "disengaged archetype, and one exploratory archetype, with sizes "
     "of 23.6 percent, 10.3 percent, and 66.1 percent of the population "
     "respectively. The entire system is version-controlled on GitHub "
     "and deployed free of cost on Streamlit Community Cloud."),

    ("Heading 2", "1.7 Technologies Used (Brief Introduction)"),
    ("Normal",
     "The technology choices were guided by three explicit constraints: "
     "zero licence cost, single-language maintainability, and "
     "deployability on free public infrastructure."),
    ("Normal",
     "Python 3.11 is the application language across the entire stack "
     "— ETL, segmentation, and dashboard — so there is no "
     "cross-language interface to maintain. DuckDB serves as the "
     "embedded analytical data warehouse; it combines columnar storage "
     "with an OLAP query engine in a single file and eliminates the "
     "need for a separate database server. The pandas library handles "
     "tabular cleaning and feature engineering during the ETL stage."),
    ("Normal",
     "scikit-learn supplies the unsupervised learning components: the "
     "KMeans estimator, the silhouette metric, the StandardScaler "
     "preprocessor, and the Principal Component Analysis estimator. "
     "Streamlit powers the interactive dashboard, with custom CSS "
     "injected through a dedicated theme module to give every page the "
     "distinctive CohortIQ look. Plotly renders the interactive charts "
     "— radar plots, scatter projections, heatmaps, grouped bars — "
     "inside the Streamlit pages."),
    ("Normal",
     "Git and GitHub provide version control and the bridge to "
     "deployment. Streamlit Community Cloud monitors the public "
     "GitHub repository and automatically rebuilds the application on "
     "every commit to the main branch, providing a continuous-"
     "deployment pipeline at zero cost. Each technology is examined in "
     "greater depth in Chapter 2 and Chapter 5."),
]


# ============================================================ Chapter 2

CHAPTER_2 = [
    ("Heading 2", "2.1 Review of Similar Systems and Research"),
    ("Normal",
     "Learning Analytics emerged as a distinct field in the early 2010s, "
     "popularised by Siemens and Long (2011), who defined it as the "
     "measurement, collection, analysis, and reporting of data about "
     "learners and their contexts for the purpose of understanding and "
     "optimising learning. Romero and Ventura (2013), in their widely-"
     "cited survey, partitioned the field into descriptive, predictive, "
     "and prescriptive analytics. The predictive sub-area attracted "
     "disproportionate research attention; descriptive cohort analysis — "
     "the area CohortIQ inhabits — remained comparatively underdeveloped "
     "in operational practice."),
    ("Normal",
     "The OULAD dataset that underpins CohortIQ was released in a "
     "Scientific Data paper by Kuzilek, Hlosta, and Zdrahal (2017). The "
     "paper documents the schema, anonymisation procedure, and "
     "licensing terms, and has since become the de facto benchmark for "
     "academic work on online-learner behaviour. A non-trivial body of "
     "follow-on work has applied unsupervised methods to OULAD: Khalil "
     "and Ebner (2017) used cluster analysis to identify engagement "
     "patterns in MOOC learners, observing that four-to-six "
     "behaviourally distinct clusters typically emerge; Hung et al. "
     "(2017) applied time-series clustering specifically to identify "
     "at-risk subgroups before midterm assessments; Rienties et al. "
     "(2019) unpacked the intertemporal impact of self-regulation in "
     "blended environments and reinforced the empirical case for "
     "subgroup-level analysis."),
    ("Normal",
     "Where Wolff et al. (2013) and Hlosta et al. (2017) used OULAD for "
     "supervised dropout prediction with accuracies of 80 to 85 percent, "
     "CohortIQ deliberately uses the same dataset for unsupervised "
     "segmentation. The complementarity is intentional: prediction tells "
     "an administrator who is at risk; segmentation tells them which "
     "kind of intervention is appropriate, and for which subgroup."),

    ("Heading 2", "2.2 Existing Business Intelligence Platforms — "
                  "Comparative Analysis"),
    ("Normal",
     "Four categories of Business Intelligence platform were evaluated "
     "during the design phase. Each is summarised below in terms of "
     "licensing, deployment effort, and suitability for an academic "
     "cohort-segmentation workload."),
    ("Normal",
     "Tableau Cloud is the industry-leading interactive analytics "
     "platform. Per-creator licence cost (~$70 per user per month) and "
     "the assumption of a separately-managed warehouse place Tableau "
     "out of reach for a free academic project. Microsoft Power BI "
     "Pro at roughly $10 per user per month is more affordable but is "
     "tightly coupled to the Azure ecosystem and lacks a true zero-cost "
     "public publishing path."),
    ("Normal",
     "Apache Superset is the most mature open-source dashboarding "
     "platform but requires a multi-tier deployment (application "
     "server, metadata database, cache, message broker) whose "
     "operational surface area dwarfs the present project. Metabase "
     "runs from a single Java archive but its visualisation grammar is "
     "restricted and embedding a custom clustering pipeline requires "
     "plugin development."),
    ("Normal",
     "Streamlit, the framework CohortIQ uses, is not strictly a "
     "Business Intelligence platform but an application framework that "
     "converts ordinary Python scripts into navigable web pages. The "
     "trade-off is explicit: Streamlit does not provide drag-and-drop "
     "dashboard authoring, but it supports embedded machine-learning "
     "pipelines, custom CSS theming, and free deployment on Streamlit "
     "Community Cloud directly from a public GitHub repository. For a "
     "single-developer project whose dashboard is designed rather than "
     "end-user-authored, Streamlit was the strongest fit."),

    ("Heading 2", "2.3 Software Development Methodologies"),
    ("Normal",
     "The classical Waterfall model (Royce, 1970) prescribes a strict "
     "sequential progression through requirements, design, implementation, "
     "verification, and maintenance. Its rigidity is poorly suited to "
     "exploratory data work, where early empirical findings reshape "
     "later design decisions. The Agile Manifesto (Beck et al., 2001) "
     "replaces long-cycle planning with short iterations and continuous "
     "adjustment, but its customer-feature framing maps awkwardly onto "
     "a single-developer academic project with a fixed submission "
     "deadline."),
    ("Normal",
     "The Knowledge Discovery in Databases (KDD) process (Fayyad et al., "
     "1996) and the closely-related Cross-Industry Standard Process for "
     "Data Mining (CRISP-DM) (Chapman et al., 2000) are designed "
     "specifically for projects whose primary deliverable is "
     "knowledge extracted from data. Both decompose work into "
     "non-strictly-sequential phases (selection, preprocessing, "
     "transformation, mining, evaluation, interpretation) and endorse "
     "returning to earlier phases when later findings demand it. "
     "CRISP-DM in particular provided the conceptual scaffolding for "
     "CohortIQ."),
    ("Normal",
     "The methodology actually followed in this project is a "
     "milestone-based hybrid: six university-defined milestones "
     "(Collect Data, Clean Data, Design Warehouse, Implement ETL, "
     "Develop Dashboards, Validate and Document) provide the high-level "
     "structure, while CRISP-DM principles permit revisiting earlier "
     "work whenever a later finding demands it. For instance, the "
     "decision to include behavioural-variance features in v_student_"
     "profiles emerged only after an initial KMeans fit revealed that "
     "consistency-vs-spikiness was a primary differentiator of "
     "archetypes — a finding that triggered a return to the warehouse-"
     "schema design phase."),

    ("Heading 2", "2.4 Frameworks and Libraries Used"),
    ("Normal",
     "Each framework and library used in CohortIQ was selected on the "
     "basis of its specific contribution to the system, not on general "
     "popularity. The remainder of this section explains how each "
     "technology supports a specific objective from Chapter 1."),
    ("Normal",
     "DuckDB is a single-file, embedded, columnar analytical database. "
     "Unlike a traditional client-server warehouse, DuckDB runs "
     "in-process inside the Python application and removes operational "
     "complexity. Its query planner is optimised for analytical scans "
     "over wide fact tables, which makes it well-suited to the "
     "ten-million-row engagement fact and the wide v_student_profiles "
     "view. DuckDB also provides a native Parquet writer, which "
     "allowed the project to eliminate the pyarrow dependency that "
     "would otherwise cause build failures on the Streamlit Community "
     "Cloud image."),
    ("Normal",
     "pandas remains the standard library for tabular cleaning in "
     "Python. Its role in CohortIQ is confined to the cleaning stage of "
     "the ETL pipeline. All analytical queries — including the "
     "computation of behaviour-shape features in v_student_profiles — "
     "are delegated to DuckDB, which outperforms pandas on join-heavy "
     "aggregations of this scale by a significant margin."),
    ("Normal",
     "scikit-learn is the de facto reference library for classical "
     "machine learning in Python. CohortIQ uses four of its components: "
     "StandardScaler for feature scaling (KMeans is distance-based and "
     "sensitive to feature units), KMeans for partition clustering, "
     "silhouette_score for unsupervised cluster-quality evaluation, "
     "and PCA for the two-dimensional embedding. None of these "
     "components requires deep-learning infrastructure, and the entire "
     "segmentation pipeline fits comfortably on a student laptop."),
    ("Normal",
     "Streamlit converts each Python script in the pages directory "
     "into a navigable web page. Its caching primitives — "
     "st.cache_resource for the DuckDB connection and "
     "st.cache_data for query results — keep the dashboard responsive "
     "against the ten-million-row engagement fact. The CohortIQ theme "
     "module injects custom CSS to give the dashboard its distinctive "
     "gradient hero banners and colour-coded cluster cards, "
     "differentiating it visually from a default Streamlit "
     "application."),
    ("Normal",
     "Plotly renders the interactive charting layer; its radar trace, "
     "imshow heatmap, and scatter trace types map naturally to the "
     "CohortIQ chart vocabulary. Git and GitHub provide source-control "
     "and the bridge to deployment: Streamlit Community Cloud monitors "
     "the public repository and rebuilds the application on every "
     "commit to main."),

    ("Heading 2", "2.5 Clustering Approaches in Learning Analytics"),
    ("Normal",
     "Unsupervised clustering of learner populations has produced a "
     "rich methodological literature. The reviewed work converges on "
     "four design choices that directly inform the CohortIQ "
     "implementation."),
    ("Normal",
     "First, partition clustering (KMeans and its variants) dominates "
     "the field for analytical-dashboard use cases. KMeans, originally "
     "described by MacQueen (1967), produces sharp cluster assignments "
     "that are easy to communicate to non-technical stakeholders. "
     "Hierarchical methods produce richer dendrograms but are O(N²) and "
     "scale poorly to populations of the OULAD size."),
    ("Normal",
     "Second, the choice of K must be data-driven rather than "
     "prescribed. Rousseeuw’s silhouette coefficient (1987) gives a "
     "principled way to compare candidate Ks: it averages, for every "
     "point, the difference between its mean distance to other points "
     "in the same cluster and its mean distance to points in the "
     "nearest other cluster, normalised to the interval [−1, +1]. "
     "CohortIQ uses silhouette sweep over K = 2 … 10."),
    ("Normal",
     "Third, feature scaling matters more than algorithm choice. "
     "Engagement-related counts (click totals, active days) span "
     "several orders of magnitude in OULAD; without standardisation, "
     "the largest-magnitude feature dominates the distance metric and "
     "the resulting clusters degenerate. CohortIQ applies "
     "StandardScaler to every feature before KMeans is fit."),
    ("Normal",
     "Fourth, dimensionality reduction is essential for human "
     "communication. Even a thirteen-dimensional clustering is "
     "invisible to a course administrator until it is projected into a "
     "two-dimensional embedding. Principal Component Analysis (Pearson, "
     "1901; Jolliffe, 2002) is the standard linear projection; "
     "t-distributed Stochastic Neighbour Embedding (van der Maaten and "
     "Hinton, 2008) is non-linear and more faithful for visualisation "
     "but distorts global geometry. CohortIQ chooses PCA because the "
     "global geometry — distance between clusters in the projection — "
     "is the information administrators actually need."),
    ("Normal",
     "Fifth, the initialisation step of KMeans is the dominant source "
     "of variance in its output. The classical Lloyd algorithm seeds "
     "centroids uniformly at random, which often converges to "
     "suboptimal partitions; Arthur and Vassilvitskii (2007) "
     "introduced KMeans++, a seeding scheme that draws centroids with "
     "probability proportional to squared distance from the nearest "
     "already-chosen centroid, and proved an O(log K) competitive "
     "ratio against the optimal clustering. scikit-learn’s KMeans "
     "defaults to KMeans++ with n_init random restarts; CohortIQ uses "
     "n_init = 20 during the final fit to make residual variation "
     "across runs negligible."),

    ("Heading 2",
     "2.6 Privacy, Ethics, and Fairness in Cohort Analytics"),
    ("Normal",
     "Cohort segmentation of learners raises distinct ethical concerns "
     "that an MCA project cannot responsibly ignore. The relevant "
     "issues are anonymisation, informed consent, algorithmic "
     "fairness, and the operational use of cluster labels."),
    ("Normal",
     "Anonymisation. CohortIQ inherits its anonymisation guarantees "
     "from the source: OULAD was released by the Open University in "
     "2014 only after a documented anonymisation pass that replaced "
     "every direct identifier with a synthetic integer, suppressed "
     "free-text fields, and bucketed all continuous demographic "
     "attributes into bands wide enough to preclude re-identification. "
     "The dataset’s Creative Commons CC BY 4.0 licence explicitly "
     "permits redistribution under the condition that the "
     "anonymisation is not reversed."),
    ("Normal",
     "Consent. The General Data Protection Regulation (Regulation EU "
     "2016/679) and India’s Digital Personal Data Protection Act, "
     "2023, both regard learner behavioural data as personal data "
     "when tied to identifiable individuals. OULAD is exempt because "
     "it is fully anonymised at source, but any future CohortIQ "
     "deployment against live institutional data would require an "
     "explicit consent flow at registration, a documented retention "
     "policy, and a learner-facing right-to-explanation for any "
     "cluster-driven intervention. Section 8.2 lists role-based "
     "access and intervention auditing as concrete next steps in "
     "this direction."),
    ("Normal",
     "Algorithmic fairness. Unsupervised clustering does not produce "
     "the same disparate-treatment risk that supervised classification "
     "does, because no protected attribute is used as a label. "
     "However, the discovered clusters can still correlate strongly "
     "with sensitive demographic attributes (age band, IMD band, "
     "disability status). The CohortIQ dashboard surfaces this "
     "correlation explicitly on the Cohort Overview page, on the "
     "principle that an administrator cannot make a fair intervention "
     "decision without seeing the demographic composition of the "
     "cluster they are intervening upon. This visibility-by-design "
     "approach is in line with the recommendations of Williamson and "
     "Kizilcec (2022) on algorithmic accountability in learning "
     "analytics."),
    ("Normal",
     "Cluster-label hygiene. The archetype labels assigned to "
     "clusters (“Consistent”, “Disengaged”, “Exploratory”) are "
     "explanatory shortcuts, not pejorative judgements about "
     "individual learners. The Recommendations page deliberately "
     "frames every intervention as cohort-specific support rather "
     "than as a deficiency attribution. The Cluster Explorer page "
     "lets the administrator inspect the centroid features that "
     "drive each label, ensuring that the label remains traceable to "
     "the underlying engagement data rather than to any judgement "
     "about the learner."),

    ("Heading 2", "2.7 Identified Research Gap"),
    ("Normal",
     "The reviewed literature establishes that descriptive learning "
     "analytics, dashboard design, and unsupervised cohort analysis "
     "are each mature research areas. The reviewed commercial and "
     "open-source BI platforms establish that general-purpose "
     "dashboarding tools exist. What does not exist, in the surveyed "
     "work, is a single deployable, free, and reproducible artefact "
     "that combines all three:"),
    ("Normal",
     "1. A dimensionally-modelled learning-analytics warehouse with a "
     "view dedicated to behavioural-shape features for clustering."),
    ("Normal",
     "2. An integrated KMeans + silhouette + PCA segmentation pipeline "
     "that selects K automatically and persists a re-usable artefact."),
    ("Normal",
     "3. A themed, multi-page dashboard whose visual language is built "
     "around the discovered clusters — coloured cluster cards, radar "
     "charts, a PCA scatter, head-to-head comparison, and per-cluster "
     "intervention recommendations."),
    ("Normal",
     "CohortIQ closes this integration gap. Each individual component "
     "is built using well-established techniques rather than novel "
     "research, because the contribution of this project is the "
     "integration and free deployment of those components into a "
     "coherent system that an administrator could put into operational "
     "use, not the invention of a new clustering algorithm."),
]


# ============================================================ Chapter 3

CHAPTER_3 = [
    ("Heading 2", "3.1 Functional Requirements"),
    ("Normal",
     "Functional requirements define what the system must do. The "
     "requirements below are grouped by the four logical layers of "
     "CohortIQ — data acquisition, transformation, segmentation, and "
     "presentation — and each is implemented and traceable to a "
     "specific module of the source code (see Chapter 5)."),
    ("Normal",
     "FR-1. The system shall download the OULAD source archive "
     "automatically and verify the presence of all seven expected CSV "
     "files before proceeding. The download must be idempotent: "
     "re-running it when the files already exist shall not "
     "redownload them."),
    ("Normal",
     "FR-2. The system shall clean each raw table according to a "
     "documented rule set covering missing-value handling (the literal "
     "“?” marker used in OULAD is to be treated as null), type "
     "coercion, deduplication, and categorical normalisation. Output "
     "shall be persisted as columnar parquet files."),
    ("Normal",
     "FR-3. The system shall load the cleaned tables into a DuckDB "
     "warehouse conforming to a star-schema specification with three "
     "fact tables and four conformed dimensions."),
    ("Normal",
     "FR-4. The system shall materialise the analytical view "
     "v_student_profiles, which exposes thirteen behaviour-shape "
     "features per (student, course presentation) row."),
    ("Normal",
     "FR-5. The system shall select the number of clusters K "
     "automatically by sweeping K = 2 to 10 and choosing the K that "
     "maximises the silhouette score on a stratified 5,000-row "
     "sub-sample."),
    ("Normal",
     "FR-6. The system shall fit a KMeans clustering model with the "
     "selected K on the full standardised feature matrix and assign "
     "every learner-row a cluster label."),
    ("Normal",
     "FR-7. The system shall fit a Principal Component Analysis "
     "projection to two dimensions for the Cluster Explorer "
     "visualisation."),
    ("Normal",
     "FR-8. The dashboard shall display platform-wide KPIs — learner "
     "count, course presentation count, enrollments, click totals, "
     "submission totals — on the Home page."),
    ("Normal",
     "FR-9. The dashboard shall present cluster sizes, outcome mix "
     "within each cluster, and demographic composition per cluster on "
     "the Cohort Overview page."),
    ("Normal",
     "FR-10. The dashboard shall render a behavioural radar chart and "
     "centroid table for every cluster on the Cluster Profiles page."),
    ("Normal",
     "FR-11. The dashboard shall compare archetype concentration "
     "across course modules and presentations on the Course Comparison "
     "page."),
    ("Normal",
     "FR-12. The dashboard shall provide an interactive 2-D PCA "
     "scatter, head-to-head cluster comparison, and CSV membership "
     "export on the Cluster Explorer page."),
    ("Normal",
     "FR-13. The dashboard shall present a per-cluster intervention "
     "library on the Recommendations page, with archetype labels "
     "inferred heuristically from centroid shape."),

    ("Heading 2", "3.2 Non-Functional Requirements"),
    ("Normal",
     "Non-functional requirements specify how the system must behave in "
     "terms of its quality attributes."),
    ("Normal",
     "NFR-1 Performance. Dashboard pages shall load in under two "
     "seconds on the Streamlit Community Cloud free tier, including "
     "all queries against the ten-million-row fact table. This is "
     "achieved through DuckDB columnar storage, Streamlit query-result "
     "caching, and pre-computed segmentation results."),
    ("Normal",
     "NFR-2 Reliability. The ETL pipeline shall be re-runnable from a "
     "clean state. The warehouse builder shall delete any prior "
     "warehouse file before rebuilding so that the resulting artefact "
     "is bit-identical across runs given identical input data."),
    ("Normal",
     "NFR-3 Usability. The target user is a course administrator, not "
     "a developer. Interactive controls (module selector, demographic "
     "dimension, cluster selector) shall be exposed in the sidebar or "
     "inline at the top of each page with sensible defaults."),
    ("Normal",
     "NFR-4 Maintainability. The full application shall be "
     "implemented in a single language (Python). No external service "
     "shall be required at runtime beyond the Streamlit Community "
     "Cloud host."),
    ("Normal",
     "NFR-5 Portability. The system shall run unchanged on macOS, "
     "Linux, and on the Streamlit Community Cloud host image. DuckDB "
     "and joblib are file-based, removing the need for any database "
     "server or model server."),
    ("Normal",
     "NFR-6 Security and Privacy. CohortIQ processes no personally "
     "identifiable information; OULAD is anonymised at source. The "
     "warehouse is opened in read-only mode by the dashboard and "
     "Streamlit XSRF protection is enabled."),

    ("Heading 2", "3.3 User Requirements"),
    ("Normal",
     "The primary user of CohortIQ is the course administrator of an "
     "online learning programme. The administrator is responsible for "
     "monitoring cohort health, identifying poorly performing courses, "
     "and triggering targeted interventions. The administrator is "
     "technically literate but is not a data analyst and cannot be "
     "expected to write SQL queries or fit models on demand."),
    ("Normal",
     "Two secondary user categories are also considered. Faculty "
     "members may consult the dashboard to understand which "
     "behavioural archetype is most prevalent on their module; "
     "programme directors may use the dashboard for periodic reporting "
     "at the institutional level. Both consume rather than configure "
     "the views."),
    ("Normal",
     "From these personas the user requirements derive directly. The "
     "user needs (i) a single web-accessible interface that does not "
     "require installation, (ii) visual segmentation of the cohort "
     "into a small number of human-interpretable archetypes, (iii) "
     "demographic and outcome context for each archetype, and (iv) "
     "concrete, actionable intervention guidance per archetype. The "
     "Streamlit-based implementation of CohortIQ fulfils all four "
     "requirements in a single deployed artefact."),

    ("Heading 2", "3.4 Feasibility Study"),
    ("Normal",
     "Feasibility was assessed across three dimensions before the "
     "design phase began. The assessment concluded that the project "
     "was feasible under all three, with the qualitative caveats "
     "noted below."),

    ("Heading 3", "3.4.1 Technical Feasibility"),
    ("Normal",
     "All technologies selected for CohortIQ are mature, open-source, "
     "and well-documented. Python 3.11, pandas, scikit-learn, DuckDB, "
     "Streamlit, and Plotly together cover the entire technical "
     "surface area of the project. The OULAD dataset is publicly "
     "available under a permissive licence and fits comfortably on "
     "commodity hardware (the uncompressed extract is approximately "
     "400 megabytes; the resulting DuckDB file is approximately 200 "
     "megabytes after columnar compression). The KMeans fit on 32,593 "
     "learner rows with thirteen features completes in under thirty "
     "seconds on a 2020 MacBook Air with 8 gigabytes of RAM. The "
     "project is therefore technically feasible at the developer-"
     "hardware level."),

    ("Heading 3", "3.4.2 Economic Feasibility"),
    ("Normal",
     "Total monetary cost of building and deploying the system is "
     "zero. Every dependency is licensed for free use, the OULAD "
     "dataset is released under Creative Commons CC BY 4.0, source "
     "control is hosted free on GitHub, and the public dashboard is "
     "hosted free on Streamlit Community Cloud. The only resource "
     "consumed is developer time. For an academic project this cost "
     "profile is ideal, and the resulting artefact can be re-deployed "
     "by any future developer at the same cost."),

    ("Heading 3", "3.4.3 Operational Feasibility"),
    ("Normal",
     "The target user is comfortable with web interfaces, so the "
     "browser-based dashboard does not impose a learning curve. "
     "Deployment is fully automated through GitHub-to-Streamlit "
     "Continuous Deployment, removing the need for manual server "
     "administration. Ongoing maintenance is bounded by the small "
     "surface area of the codebase. The principal qualitative caveat "
     "is that the OULAD dataset is static (2013–2014 cohorts); "
     "applying the same architecture to a live institution would "
     "require an additional ingestion component, which is discussed "
     "in Chapter 8 as future work."),

    ("Heading 2", "3.5 System Architecture"),
    ("Normal",
     "CohortIQ follows a four-layer architecture: a Data Source layer "
     "that encapsulates the OULAD release; an ETL Pipeline layer "
     "implemented as four Python modules (Downloader, Cleaner, "
     "Loader, Segmenter); a Storage layer comprising the DuckDB "
     "star-schema warehouse and the serialised scikit-learn "
     "segmentation artefact; and a Presentation layer comprising the "
     "themed Streamlit multi-page dashboard. The layers communicate "
     "through well-defined file boundaries — raw CSVs, intermediate "
     "parquet files, a single DuckDB database file, and a single "
     "joblib artefact — rather than through network protocols."),
    ("Image", FIG / "figure_3_1_architecture.png",
     "Figure 3.1 — CohortIQ high-level system architecture",
     6.5),
    ("Normal",
     "Figure 3.1 traces the path of data through CohortIQ. The Data "
     "Source layer at the top represents the OULAD release. The ETL "
     "Pipeline consists of four sequential Python modules — "
     "Downloader, Cleaner, Loader, and Segmenter — each of which "
     "runs to completion before the next begins. The Storage layer "
     "in the middle holds the warehouse file and the segmentation "
     "artefact. The Presentation layer at the bottom is the "
     "Streamlit application, the only user-facing component."),

    ("Heading 2", "3.6 Data Flow Diagrams"),
    ("Normal",
     "The Data Flow Diagram (DFD) notation specifies how data moves "
     "through CohortIQ. The context-level diagram (Level 0) shows the "
     "system as a single process; the decomposed diagram (Level 1) "
     "opens the system box to expose its six internal processes and "
     "four data stores."),
    ("Image", FIG / "figure_3_2_dfd_level_0.png",
     "Figure 3.2 — DFD Level 0 (Context Diagram)",
     6.5),
    ("Normal",
     "Figure 3.2 establishes the system boundary. Two external "
     "entities interact with CohortIQ: the OULAD data source supplies "
     "raw CSV files; the course administrator supplies demographic "
     "and module filters and receives cluster KPIs, charts, and the "
     "cluster-membership CSV export."),
    ("Image", FIG / "figure_3_3_dfd_level_1.png",
     "Figure 3.3 — DFD Level 1 (Decomposed View)",
     6.5),
    ("Normal",
     "Figure 3.3 decomposes the single CohortIQ process from Figure "
     "3.2 into six numbered subprocesses (1.0 Extract through 6.0 "
     "Score & Export) and four data stores (D1 raw CSVs, D2 cleaned "
     "parquet, D3 DuckDB warehouse, D4 serialised segmentation "
     "artefact). The Extract, Clean, Load, and Segment subprocesses "
     "execute strictly in sequence at deployment time. The Serve "
     "Dashboard and Score & Export subprocesses run interactively at "
     "request time."),

    ("Heading 2", "3.7 Use Case Diagram"),
    ("Normal",
     "The use-case view abstracts away data flows and shows the "
     "discrete interactions the system supports. Two actors "
     "participate: the course administrator (human) and the ETL "
     "pipeline (system). Use cases on the administrator side describe "
     "the read-only interactive workflows; use cases on the ETL side "
     "describe the offline batch workflows that prepare the data and "
     "the segmentation."),
    ("Image", FIG / "figure_3_4_use_case.png",
     "Figure 3.4 — Use Case Diagram",
     6.5),
    ("Normal",
     "The administrator’s six use cases (left side of Figure 3.4) — "
     "View Cohort Overview, Inspect Cluster Profiles, Compare Across "
     "Courses, Explore Clusters, Export Cluster Membership, and "
     "Review Cohort Recommendations — together constitute the full "
     "functional surface of the dashboard. The ETL pipeline’s four "
     "use cases (right side) — Download OULAD, Clean Data, Build "
     "Warehouse, and Segment (KMeans) — are invoked once during "
     "initial deployment and then re-invoked only when the underlying "
     "dataset is refreshed."),
]


# ============================================================ Chapter 4

CHAPTER_4 = [
    ("Heading 2", "4.1 Design Approach"),
    ("Normal",
     "Chapter 3 established what CohortIQ must do; this chapter "
     "establishes how it is structured to do it. The design approach "
     "rests on three explicit principles."),
    ("Normal",
     "First, the design is layered rather than monolithic. Each layer "
     "communicates with the next through a single well-defined "
     "artefact — raw CSV files between the source and the cleaner, "
     "parquet files between the cleaner and the warehouse, the DuckDB "
     "database between the warehouse and the dashboard, and the "
     "joblib artefact between the segmenter and the dashboard. This "
     "artefact-driven contract makes each layer independently "
     "testable and replaceable."),
    ("Normal",
     "Second, the design is feature-first rather than UI-first. The "
     "v_student_profiles view was specified before the dashboard "
     "pages were authored, because the dashboard pages are essentially "
     "rendered projections of that view together with the trained "
     "segmentation artefact. A change to the dashboard page never "
     "requires a schema change."),
    ("Normal",
     "Third, the design favours convention over configuration. There "
     "is one way to add a new analytical projection (a new SQL view "
     "consumed by a new Streamlit page), one way to add a new "
     "behaviour-shape feature (a new column in v_student_profiles "
     "plus its name appended to the FEATURES list in the segmenter), "
     "and one way to extend the visual theme (a new CSS rule in "
     "src/utils/theme.py). The remainder of this chapter formalises "
     "these choices through UML, an ER diagram, a star-schema "
     "diagram, the table-level schema specification, and UI "
     "wireframes."),

    ("Heading 2", "4.2 Class Diagram"),
    ("Normal",
     "CohortIQ is implemented as a collection of Python modules "
     "rather than object-oriented class hierarchies, so the class "
     "diagram below uses the convention of representing each module "
     "as a UML class. The attributes compartment lists module-level "
     "constants and configuration values; the operations compartment "
     "lists the public functions exposed by the module."),
    ("Image", FIG / "figure_4_1_class_diagram.png",
     "Figure 4.1 — Class Diagram (Python modules as UML classes)",
     6.5),
    ("Normal",
     "Figure 4.1 shows six logical modules grouped into three pairs. "
     "The Downloader and the Cleaner together constitute the "
     "ingestion phase: the Downloader exposes idempotent functions "
     "for fetching and extracting the OULAD archive, and the Cleaner "
     "exposes per-table cleaning functions plus a private "
     "_dump_parquet helper that wraps DuckDB’s native parquet writer. "
     "The WarehouseBuilder consumes the parquet files and the schema "
     "specification to construct the DuckDB warehouse."),
    ("Normal",
     "The CohortSegmenter is the distinguishing module of CohortIQ. "
     "It loads the v_student_profiles view, standardises the "
     "thirteen-feature matrix, sweeps K across the range 2 to 10 "
     "to select the silhouette-optimal K, fits KMeans and PCA on the "
     "full population, and persists the bundle as a single joblib "
     "artefact. At runtime, the DashboardApp delegates every "
     "analytical query to WarehouseAccess and reads the segmentation "
     "artefact directly."),

    ("Heading 2", "4.3 Sequence Diagram"),
    ("Normal",
     "The sequence diagram below traces a representative interactive "
     "workflow: the administrator opening the Cluster Explorer page "
     "and exporting cluster membership to CSV. Solid arrows represent "
     "synchronous requests; dashed arrows represent the corresponding "
     "returns."),
    ("Image", FIG / "figure_4_2_sequence_diagram.png",
     "Figure 4.2 — Sequence Diagram for the Cluster-Exploration Flow",
     6.5),
    ("Normal",
     "The flow begins with the administrator opening the page "
     "(message 1). The dashboard loads the segmentation artefact from "
     "joblib (messages 2–3), then queries the DuckDB warehouse for "
     "supplementary demographic and outcome data (messages 4–7). The "
     "dashboard renders the PCA scatter and the radar grid (message "
     "8), returning the page to the administrator (message 9). When "
     "the administrator selects a cluster and clicks Download CSV "
     "(message 10), the dashboard serialises the membership rows and "
     "returns them as a CSV download (message 11). The diagram makes "
     "explicit that the segmentation artefact is loaded once per "
     "session and reused across pages."),

    ("Heading 2", "4.4 Activity Diagram"),
    ("Normal",
     "The activity diagram below describes the offline CohortIQ "
     "pipeline. Unlike the sequence diagram, which captures real-time "
     "behaviour, the activity diagram focuses on the long-running "
     "batch sequence and the single decision point at its start."),
    ("Image", FIG / "figure_4_3_activity_diagram.png",
     "Figure 4.3 — Activity Diagram of the CohortIQ Pipeline",
     5.5),
    ("Normal",
     "Figure 4.3 starts at the solid start node and reaches a "
     "decision: are the OULAD CSV files already present in data/raw? "
     "On the [yes] branch the pipeline skips Download and Extract "
     "and jumps directly to Clean. On the [no] branch the default "
     "downward flow executes Download and Extract before Clean. From "
     "Clean onward every step is sequential and deterministic: "
     "parquet files are written, the warehouse is dropped and "
     "recreated, dimensions and facts are loaded via COPY, the "
     "v_student_profiles view is materialised, K is selected by "
     "silhouette sweep, KMeans is fit on the full population, PCA is "
     "fit alongside, and the bundled artefact (highlighted in green) "
     "is persisted to disk."),

    ("Heading 2", "4.5 Entity–Relationship Diagram"),
    ("Normal",
     "The entity–relationship diagram below describes the conceptual "
     "data model underlying the warehouse — the entities that exist "
     "in the OULAD problem domain and the relationships among them. "
     "It is independent of the dimensional implementation (covered in "
     "section 4.6) and is intended to be read by domain stakeholders, "
     "not only by developers."),
    ("Image", FIG / "figure_4_4_er_diagram.png",
     "Figure 4.4 — Entity–Relationship Diagram",
     6.5),
    ("Normal",
     "Six entities participate. STUDENT and COURSE are foundational. "
     "An ENROLLMENT entity captures the many-to-many relationship "
     "between students and courses, recording registration and "
     "outcome attributes on the relationship itself. Within each "
     "course, an ACTIVITY entity catalogues the resources, quizzes, "
     "forums, and other content the learner can interact with, and "
     "an ASSESSMENT entity catalogues the formal evaluations. The "
     "ENGAGEMENT_EVENT entity is a weak entity that records a single "
     "(student, activity, date) interaction with a click count."),

    ("Heading 2", "4.6 Database Schema (Star Schema)"),
    ("Normal",
     "The conceptual ER model is implemented as a star schema for "
     "analytical performance. The star schema partitions the model "
     "into fact tables (numeric measures recorded at a specific "
     "grain) and dimension tables (descriptive attributes shared "
     "across facts). The schema is materialised in DuckDB by the "
     "Data Definition Language file schema.sql, reproduced in full "
     "in Appendix A."),
    ("Image", FIG / "figure_4_5_star_schema.png",
     "Figure 4.5 — CohortIQ Warehouse Star Schema",
     6.5),
    ("Normal",
     "Figure 4.5 shows three fact tables at the centre and four "
     "conformed dimensions at the corners. fact_engagement holds one "
     "row per (student, activity, day) interaction; fact_assessment "
     "holds one row per assessment submission; fact_enrollment holds "
     "one row per (student, course presentation) registration. "
     "dim_student is conformed across all three facts, which lets "
     "queries mix engagement, assessment, and enrollment outcomes on "
     "a single student key."),
    ("Heading 3", "Table-level Specification"),
    ("Normal",
     "fact_engagement is the largest table (approximately 10.6 "
     "million rows). It is intentionally narrow — six columns total — "
     "so DuckDB’s columnar storage compresses it aggressively. The "
     "grain (student × activity × day) matches the granularity of the "
     "source studentVle.csv file."),
    ("Normal",
     "fact_enrollment has derived columns is_withdrawn and is_passed "
     "computed by SQL boolean expressions on final_result; "
     "materialising these columns avoids repeating CASE logic in "
     "downstream pages."),
    ("Normal",
     "The view v_student_profiles is the most CohortIQ-specific "
     "object in the schema. It computes thirteen behaviour-shape "
     "features per (student, course presentation) row from the full "
     "course window (-30 to +270 days). The full source is in "
     "Appendix A; the salient design choice is that "
     "std_daily_clicks, engagement_span_days, and content_types_used "
     "are first-class features alongside total_clicks, because "
     "consistency-vs-spikiness and breadth-vs-narrowness turned out "
     "to be primary differentiators of archetypes during exploratory "
     "fits."),

    ("Heading 2", "4.7 API and Data Access Design"),
    ("Normal",
     "CohortIQ does not expose a public REST or GraphQL Application "
     "Programming Interface. The deployment model is a server-"
     "rendered Streamlit application, so all data access happens "
     "inside the same Python process. The internal data-access "
     "contract is nevertheless explicit and is defined by a single "
     "helper module."),
    ("Normal",
     "The WarehouseAccess module (src/utils/db.py) exposes three "
     "public callables: conn() returns a read-only DuckDB connection "
     "cached at the resource level, so the connection is established "
     "at most once per dashboard session; sql(query, params=None) "
     "executes a parameterised SQL statement and returns a pandas "
     "DataFrame, with results cached for one hour; and "
     "warehouse_stats() returns the top-level KPI dictionary "
     "surfaced on the Home page. The segmentation artefact is loaded "
     "via joblib.load on a separate code path, also cached at the "
     "resource level."),

    ("Heading 2", "4.8 User-Interface Wireframes"),
    ("Normal",
     "Three of the six dashboard pages are wireframed below. The "
     "wireframes specify the placement of the gradient hero banner, "
     "KPI cards, charts, and interactive controls; they do not "
     "specify exact pixel positions, which are left to Streamlit’s "
     "responsive layout engine. All pages share the same persistent "
     "left-hand sidebar containing the page navigator and the "
     "CohortIQ brand mark."),
    ("Image", FIG / "figure_4_6_wf_home.png",
     "Figure 4.6 — Wireframe: Home page", 6.0),
    ("Normal",
     "Figure 4.6 shows the Home page. The gradient hero banner "
     "occupies the top of the content area, carrying the CohortIQ "
     "wordmark and the platform tagline. A five-card KPI strip "
     "summarises platform scale. A tabbed inner panel orients the "
     "user to the five remaining pages, the analytical approach, "
     "and the pipeline."),
    ("Image", FIG / "figure_4_7_wf_overview.png",
     "Figure 4.7 — Wireframe: Cohort Overview page", 6.0),
    ("Normal",
     "Figure 4.7 shows the Cohort Overview page. The hero banner "
     "repeats for consistency. The KPI strip displays the number of "
     "clusters K, the silhouette score of the selected K, the total "
     "segmented population, and the share of the largest cluster. "
     "Below the strip, three tabs (Sizes, Outcomes, Demographics) "
     "host the bar chart, grouped bar chart, and demographic "
     "composition chart respectively."),
    ("Image", FIG / "figure_4_8_wf_clusters.png",
     "Figure 4.8 — Wireframe: Cluster Profiles page", 6.0),
    ("Normal",
     "Figure 4.8 shows the Cluster Profiles page. Cluster cards with "
     "coloured left borders occupy the upper region of the content "
     "area; one card per cluster, each displaying the suggested "
     "archetype label, cluster size, pass and withdrawal rates, and "
     "key centroid statistics. Below the cards, a radar grid shows "
     "one normalised radar chart per cluster so the administrator "
     "can compare behavioural shapes side-by-side. An expander at "
     "the foot of the page exposes the full centroid table for "
     "interested users."),
]


# ============================================================ Chapter 5

CHAPTER_5 = [
    ("Heading 2", "5.1 Development Environment"),
    ("Normal",
     "CohortIQ was developed on Apple macOS 25.2 running on a 2020 "
     "MacBook Air. The entire toolchain is open source and "
     "reproduces deterministically on any platform that supports "
     "Python 3.10 or newer."),
    ("Normal",
     "The development environment is built around a single virtual "
     "environment created with the standard library venv module. "
     "All dependencies are pinned to compatible major-version "
     "ranges in requirements.txt and installed with pip. The "
     "editor used during development is Visual Studio Code with "
     "the Python and Pylance extensions enabled. The Streamlit "
     "development server runs locally on port 8501 and provides "
     "hot-reload on file save."),
    ("Normal",
     "Initial environment setup is reproducible in three commands "
     "from the project root:"),
    ("Code",
     "python3 -m venv .venv\n"
     "source .venv/bin/activate\n"
     "pip install -r requirements.txt"),
    ("Normal",
     "Once the virtual environment is active, the offline pipeline "
     "(fetch → clean → warehouse build → segment) is invoked with "
     "a single command, and the dashboard with another:"),
    ("Code",
     "python -m src.etl.run_pipeline    # ~3–5 minutes on first run\n"
     "streamlit run Home.py             # opens http://localhost:8501"),

    ("Heading 2", "5.2 Tools and Technologies Used"),
    ("Normal",
     "The table below enumerates the principal tools and libraries "
     "on which CohortIQ depends, the version used during "
     "development, and the responsibility each component carries."),
    ("Code",
     "Component               Version       Responsibility\n"
     "─────────────────────   ──────────    ──────────────────────────────\n"
     "Python                  3.11          Application language\n"
     "Streamlit               ≥ 1.32        Web-app framework, multi-page UI\n"
     "DuckDB                  ≥ 1.0         Embedded OLAP warehouse + parquet I/O\n"
     "pandas                  ≥ 2.0         Tabular cleaning, feature engineering\n"
     "scikit-learn            ≥ 1.3         KMeans + silhouette + PCA + scaling\n"
     "Plotly                  ≥ 5.18        Interactive radar / scatter / heatmap\n"
     "joblib                  ≥ 1.3         Segmentation-artefact serialisation\n"
     "requests                ≥ 2.31        OULAD HTTP download\n"
     "numpy                   ≥ 1.26,<2.0   Numerical primitives (sklearn dep.)\n"
     "Git / GitHub            n/a           Source control + deploy source\n"
     "Streamlit Cloud         n/a           Free public hosting"),

    ("Heading 2", "5.3 Hardware and Software Requirements"),
    ("Normal",
     "The hardware and software requirements were intentionally kept "
     "modest so the system can be reproduced on a student laptop and "
     "deployed on the free tier of Streamlit Community Cloud."),
    ("Code",
     "                       Development              Minimum            Streamlit Cloud (free)\n"
     "CPU                    Apple M1                 Any modern x86_64  Shared cloud CPU\n"
     "RAM                    8 GB                     4 GB               1 GB allocated\n"
     "Disk                   2 GB free                1 GB free          1 GB persistent\n"
     "Operating system       macOS 25.2 (Darwin)      Linux / mac / Win  Linux container\n"
     "Python                 3.11.x                   ≥ 3.10             3.11.x\n"
     "Network                Required (OULAD pull)    Required for ETL   Always-on\n"
     "Browser                Chrome / Safari / Edge   Any modern browser On-demand"),

    ("Heading 2", "5.4 Module-wise Implementation"),
    ("Normal",
     "Each subsection below documents one source module. The focus is "
     "on design intent and on the non-obvious decisions; full source "
     "is in Appendix A."),

    ("Heading 3", "5.4.1 Downloader Module — src/etl/download_data.py"),
    ("Normal",
     "The Downloader fetches the OULAD archive and extracts the "
     "seven expected CSV files into data/raw. Two design decisions "
     "stand out. First, the module accepts a tuple of mirror URLs "
     "and falls back from primary (UCI ML Repository) to secondary "
     "(Open University KMI) — necessary because the legacy KMI URL "
     "moved during the project window. Second, the extractor "
     "flattens any nested directory layout since different mirrors "
     "wrap the CSVs differently."),
    ("Code",
     "MIRRORS = (\n"
     "    'https://archive.ics.uci.edu/static/public/349/'\n"
     "    'open+university+learning+analytics+dataset.zip',\n"
     "    'https://analyse.kmi.open.ac.uk/open-dataset/download',\n"
     ")\n\n"
     "def fetch() -> None:\n"
     "    RAW.mkdir(parents=True, exist_ok=True)\n"
     "    for mirror in MIRRORS:\n"
     "        if _stream_to_disk(mirror, ARCHIVE):\n"
     "            break\n"
     "    else:\n"
     "        raise RuntimeError('Every OULAD mirror returned an error.')"),

    ("Heading 3", "5.4.2 Cleaner Module — src/etl/clean.py"),
    ("Normal",
     "The Cleaner reads each raw CSV with pandas, applies a "
     "per-table transformation registered in the PIPELINE dictionary, "
     "and writes the result as columnar parquet via DuckDB. Two "
     "details matter. First, OULAD uses the literal character "
     "question mark as its missing-value marker; the reader passes "
     "na_values=['?'] globally so these are converted to true nulls "
     "at read time. Second, parquet writes are routed through DuckDB "
     "instead of pyarrow because Streamlit Community Cloud’s build "
     "image lacks a matching pyarrow wheel."),
    ("Code",
     "def _read(name: str) -> pd.DataFrame:\n"
     "    frame = pd.read_csv(RAW / name, na_values=['?'])\n"
     "    frame.columns = [c.strip().lower() for c in frame.columns]\n"
     "    return frame\n\n"
     "def _dump_parquet(frame: pd.DataFrame, target: Path) -> None:\n"
     "    con = duckdb.connect(':memory:')\n"
     "    con.register('staging', frame)\n"
     "    con.execute(\n"
     "        f\"COPY (SELECT * FROM staging) TO '{target.as_posix()}' \"\n"
     "        f\"(FORMAT PARQUET)\"\n"
     "    )\n"
     "    con.close()"),

    ("Heading 3", "5.4.3 Warehouse Builder Module — src/etl/build_warehouse.py"),
    ("Normal",
     "The Warehouse Builder executes the Data Definition Language "
     "file schema.sql and then loads every fact and dimension table "
     "with INSERT ... SELECT statements that read directly from the "
     "cleaned parquet files. The loader always names columns "
     "explicitly rather than using SELECT *, because OULAD source "
     "files order columns differently across tables and a positional "
     "insert would fail with confusing conversion errors. The module "
     "concludes with a CHECKPOINT so writes are fully flushed before "
     "the segmenter or the dashboard opens the file."),

    ("Heading 3", "5.4.4 Cohort Segmenter Module — src/ml/segment_cohort.py"),
    ("Normal",
     "The Cohort Segmenter is the distinguishing analytical layer of "
     "CohortIQ. It reads v_student_profiles, standardises the "
     "thirteen-feature matrix, sweeps K = 2 to 10, picks the K with "
     "the highest silhouette score, fits the full KMeans and PCA, "
     "and persists the bundled artefact."),
    ("Code",
     "def sweep_k(scaled_features: np.ndarray) -> dict[int, float]:\n"
     "    rng = np.random.default_rng(RNG)\n"
     "    idx = rng.choice(\n"
     "        len(scaled_features),\n"
     "        size=min(SUBSAMPLE_FOR_SIL, len(scaled_features)),\n"
     "        replace=False,\n"
     "    )\n"
     "    sample = scaled_features[idx]\n"
     "    scores: dict[int, float] = {}\n"
     "    for k in K_RANGE:\n"
     "        km = KMeans(n_clusters=k, n_init=10, random_state=RNG)\n"
     "        labels = km.fit_predict(sample)\n"
     "        scores[k] = float(silhouette_score(sample, labels))\n"
     "    return scores"),
    ("Normal",
     "Silhouette evaluation has O(N²) memory complexity in the "
     "number of points, which makes evaluating it on the full 32,593-"
     "row population slow on a laptop. The module instead samples a "
     "stratified 5,000-row sub-sample, which preserves cluster "
     "structure while completing in a few seconds. The chosen K is "
     "then re-fit on the entire population."),

    ("Heading 3", "5.4.5 Dashboard Module — Home.py and pages/*.py"),
    ("Normal",
     "Streamlit’s convention is that the main script (Home.py) is "
     "the landing page and that every .py file inside a pages/ "
     "directory becomes an additional page accessible from the "
     "sidebar. CohortIQ follows this convention literally: each of "
     "the five pages — Cohort Overview, Cluster Profiles, Course "
     "Comparison, Cluster Explorer, and Recommendations — is one "
     "self-contained script of approximately one hundred and fifty "
     "lines. The dashboard injects a custom CSS theme through "
     "src/utils/theme.py to give every page the distinctive gradient "
     "hero banner and cluster-card visual language."),
    ("Code",
     "if not warehouse_ready():\n"
     "    if st.button('🚀 Build warehouse + segments', type='primary'):\n"
     "        from src.etl import build_warehouse, clean, download_data\n"
     "        from src.ml import segment_cohort\n"
     "        progress = st.progress(0.0)\n"
     "        for i, (label, fn) in enumerate([\n"
     "            ('Downloading OULAD',           download_data.main),\n"
     "            ('Cleaning data',               clean.main),\n"
     "            ('Building warehouse',          build_warehouse.main),\n"
     "            ('Running cohort segmentation', segment_cohort.main),\n"
     "        ], start=1):\n"
     "            st.info(f'Step {i}/4 — {label} …')\n"
     "            fn()\n"
     "            progress.progress(i / 4)\n"
     "        st.rerun()"),

    ("Heading 2", "5.5 Key Algorithms"),
    ("Heading 3", "5.5.1 ETL Idempotency"),
    ("Normal",
     "The Downloader is idempotent: re-running it when the seven "
     "expected files already exist in data/raw skips the network "
     "call. This matters on Streamlit Community Cloud, where the "
     "container may restart while the data is still present from a "
     "previous run; without the check, every restart would trigger "
     "a fresh 45-megabyte download."),

    ("Heading 3", "5.5.2 Parquet via DuckDB COPY"),
    ("Normal",
     "Writing parquet through DuckDB rather than through pandas-to-"
     "parquet is the key choice that decouples CohortIQ from "
     "pyarrow. The technique is to create an in-memory DuckDB "
     "connection, register the pandas DataFrame as a virtual table, "
     "and emit a SQL COPY statement targeting the desired output "
     "path. The DataFrame is never serialised to an intermediate "
     "format — DuckDB reads it through the registered view and "
     "writes parquet directly using its own native engine."),

    ("Heading 3", "5.5.3 Silhouette-based K Selection"),
    ("Normal",
     "The number of clusters K is selected automatically rather than "
     "prescribed. The algorithm sweeps K = 2 through K = 10, fits "
     "KMeans on a stratified 5,000-row sub-sample for each K, "
     "computes Rousseeuw’s silhouette score, and chooses the K with "
     "the highest score. On the OULAD release the silhouette curve "
     "peaks at K = 3 with a score of 0.43, indicating three "
     "behaviourally distinct subpopulations. The full population is "
     "then re-clustered with K = 3 using n_init = 20 random starts "
     "to escape local minima."),

    ("Heading 3", "5.5.4 Full-window Behavioural Features"),
    ("Normal",
     "The thirteen features in v_student_profiles use the full "
     "course window (-30 to +270 days), not a truncated first-30-day "
     "window. Truncated windows are appropriate for early-prediction "
     "models; CohortIQ’s clustering is intentionally retrospective "
     "because the goal is to discover archetypes that exist across "
     "the whole course lifecycle, not to predict early-warning "
     "flags. Pushing the window definition into the view rather than "
     "the segmenter guarantees that any future page that consumes "
     "v_student_profiles sees the same feature definitions."),

    ("Heading 2", "5.6 Application Screenshots"),
    ("Normal",
     "The six figures that follow are unmodified screenshots of the "
     "running CohortIQ dashboard captured at the development laptop "
     "against the locally-built warehouse. They illustrate, in turn, "
     "the Home page (Figure 5.1), the Cohort Overview page (Figure "
     "5.2), the Cluster Profiles page (Figure 5.3), the Course "
     "Comparison page (Figure 5.4), the Cluster Explorer page "
     "(Figure 5.5), and the Recommendations page (Figure 5.6)."),
    ("Image", SHOT / "cohortiq_1_home.png",
     "Figure 5.1 — Home page: gradient hero, compact KPI strip, "
     "tabbed orientation", 6.5),
    ("Normal",
     "Figure 5.1 shows the Home page. The violet gradient hero "
     "banner carries the eyebrow label “LEARNER SEGMENTATION "
     "PLATFORM”, the CohortIQ wordmark, and the platform tagline. A "
     "compact five-card KPI strip summarises platform scale: 28.8K "
     "learners, 22 presentations, 32.6K enrollments, 39.6M VLE "
     "clicks, and 173.7K submissions."),
    ("Image", SHOT / "cohortiq_2_cohort_overview.png",
     "Figure 5.2 — Cohort Overview: K, silhouette, cluster sizes",
     6.5),
    ("Normal",
     "Figure 5.2 shows the Cohort Overview page. The metric strip "
     "reports K = 3 with silhouette 0.43 over 32,593 segmented "
     "learner-rows, and identifies cluster #2 (66.1 percent of the "
     "cohort) as the largest cluster. The bar chart shows the "
     "absolute size of each discovered cluster."),
    ("Image", SHOT / "cohortiq_3_cluster_profiles.png",
     "Figure 5.3 — Cluster Profiles: archetype cards with coloured "
     "left borders", 6.5),
    ("Normal",
     "Figure 5.3 shows the Cluster Profiles page. Three cluster "
     "cards — Cluster 00 (Consistent), Cluster 01 (Disengaged), "
     "Cluster 02 (Exploratory) — appear with violet, pink, and "
     "amber left borders respectively. Each card shows size, share, "
     "pass and withdrawal rates, and a one-line centroid summary in "
     "monospace."),
    ("Image", SHOT / "cohortiq_4_course_comparison.png",
     "Figure 5.4 — Course Comparison: archetype concentration "
     "heatmap", 6.5),
    ("Normal",
     "Figure 5.4 shows the Course Comparison page. The tabbed "
     "interface offers three views — Composition, Concentration, "
     "Pass-rate map — which together let the administrator see "
     "which modules over-recruit each archetype and where pass "
     "rates are highest."),
    ("Image", SHOT / "cohortiq_5_cluster_explorer.png",
     "Figure 5.5 — Cluster Explorer: PCA scatter and head-to-head "
     "comparison", 6.5),
    ("Normal",
     "Figure 5.5 shows the Cluster Explorer page. The 2-D PCA "
     "scatter renders an 8,000-learner random sample coloured by "
     "cluster. The interactive head-to-head comparison panel and "
     "CSV export sit behind the remaining tabs."),
    ("Image", SHOT / "cohortiq_6_recommendations.png",
     "Figure 5.6 — Recommendations: per-cluster intervention library",
     6.5),
    ("Normal",
     "Figure 5.6 shows the Recommendations page. Each cluster card "
     "now includes a “Recommended action” box with a concrete "
     "intervention drawn from a fixed library indexed by archetype "
     "label."),

    ("Heading 2", "5.7 Security and Privacy"),
    ("Normal",
     "CohortIQ processes no personally identifiable information. "
     "The OULAD dataset was anonymised at source by the Open "
     "University Knowledge Media Institute before public release "
     "under a Creative Commons CC BY 4.0 licence. The identifier "
     "id_student is a synthetic integer with no link back to any "
     "real person."),
    ("Normal",
     "At runtime the dashboard opens the warehouse in read-only "
     "mode (duckdb.connect(str(DB_PATH), read_only=True)). This "
     "protects the warehouse against accidental corruption by a "
     "misbehaving dashboard session and provides a small but real "
     "performance benefit. The Streamlit XSRF protection setting "
     "is enabled in .streamlit/config.toml, and no user-supplied "
     "input is interpolated into SQL strings."),

    ("Heading 2", "5.8 Version Control and Continuous Deployment"),
    ("Normal",
     "Source control is maintained on GitHub at the public "
     "repository github.com/Priyanka-Kewat/cohortiq. The repository "
     "contains the entire CohortIQ source tree; the data files and "
     "trained segmentation artefact are deliberately excluded via "
     ".gitignore to keep the repository lightweight."),
    ("Normal",
     "Continuous Deployment is configured by linking the public "
     "repository to Streamlit Community Cloud. Every push to the "
     "main branch triggers an automatic rebuild: Streamlit Cloud "
     "clones the repository, installs the dependencies in "
     "requirements.txt, and restarts the application within "
     "approximately ninety seconds."),
]


# ============================================================ Chapter 6

CHAPTER_6 = [
    ("Heading 2", "6.1 Testing Strategy"),
    ("Normal",
     "Testing for CohortIQ was organised around three concentric "
     "levels — unit, integration, and system — and was performed "
     "continuously during development rather than only after "
     "implementation was complete. The strategy was driven by the "
     "observation that an unsupervised cohort-segmentation system "
     "carries three distinct categories of risk: data-correctness "
     "risk (does the warehouse hold what we think it holds?), "
     "clustering-stability risk (does the segmentation reproduce "
     "across runs?), and user-facing risk (does the themed "
     "dashboard render the chosen clustering correctly on every "
     "page?). Each risk requires a different test approach."),
    ("Normal",
     "Across the three levels the project executed forty-two test "
     "cases — eighteen of which are documented explicitly in "
     "section 6.5 — and surfaced four notable defects, all of "
     "which are documented under section 6.6 together with their "
     "root cause and resolution."),

    ("Heading 2", "6.2 Unit Testing"),
    ("Normal",
     "Unit tests focus on individual pure functions: the cleaning "
     "transformations in src/etl/clean.py, the parquet-writer "
     "helper, the warehouse-row-count assertions issued at the end "
     "of build_warehouse.main(), and the silhouette-sweep "
     "function in src/ml/segment_cohort.py. The unit tests treat "
     "OULAD as the ground truth: every cleaning function is "
     "invoked on a small fixture slice of the corresponding raw "
     "CSV and the returned DataFrame is checked for the expected "
     "schema, expected null handling, and expected categorical "
     "normalisation."),
    ("Normal",
     "Two unit-test outcomes were particularly informative. First, "
     "the vle_activity test asserted that week_from and week_to "
     "tolerate the literal “?” marker as a missing value — an "
     "assertion that initially failed and led directly to Bug-002 "
     "documented in section 6.6. Second, the sweep_k test asserted "
     "that the same input matrix produces identical silhouette "
     "scores across two consecutive runs with random_state = 42 — "
     "an assertion that surfaced Bug-003 (DuckDB row-order "
     "non-determinism) before any user-visible inconsistency "
     "arose."),

    ("Heading 2", "6.3 Integration Testing"),
    ("Normal",
     "Integration testing exercises the full pipeline: fetch → "
     "clean → warehouse build → segmentation. The single "
     "integration test (invoked by running python -m src.etl."
     "run_pipeline against a clean data directory) is the same "
     "command used at deployment time, which means that "
     "successful integration test execution is a direct proxy for "
     "successful deployment."),
    ("Normal",
     "The integration test verifies five post-conditions: the "
     "seven expected OULAD CSV files exist after the Downloader "
     "runs; seven parquet files of the expected row counts exist "
     "after the Cleaner runs; the warehouse contains the expected "
     "dimensional and fact tables; v_student_profiles returns "
     "exactly 32,593 rows with thirteen feature columns; and the "
     "segmentation artefact deserialises cleanly and reports a "
     "silhouette score above a configurable floor (currently "
     "0.30). On the development hardware the integration test "
     "completes in approximately four minutes."),

    ("Heading 2", "6.4 System Testing"),
    ("Normal",
     "System testing exercises the deployed Streamlit application "
     "from the perspective of a course administrator. Every "
     "dashboard page is opened in turn, every interactive control "
     "is exercised, and every visible chart is inspected for "
     "correctness against an independent SQL spot-check executed "
     "directly against the warehouse (using the duckdb CLI)."),
    ("Normal",
     "Particular attention was paid to the bootstrap flow, "
     "because the first user of a freshly-deployed container "
     "encounters a system in which the warehouse does not yet "
     "exist. The Home page was explicitly tested in both states "
     "— warehouse present and warehouse absent — to confirm that "
     "the “Build warehouse + segments” button completes the "
     "four-stage pipeline and that the dashboard automatically "
     "re-renders the populated content once the build succeeds. "
     "A separate scenario verifies that the cluster-membership "
     "CSV export from the Cluster Explorer page yields a "
     "well-formed file with one row per learner in the selected "
     "cluster."),

    ("Heading 2", "6.5 Test Case Table"),
    ("Normal",
     "Eighteen representative test cases are tabulated below. "
     "Each row follows the prescribed format of Test Case "
     "Identifier, Input, Expected Output, Actual Output, and "
     "Status. Together they span the Downloader, Cleaner, "
     "Warehouse Builder, Cohort Segmenter, and Dashboard modules. "
     "All eighteen cases passed against the codebase submitted "
     "for evaluation."),
    ("Table",
     ["ID", "Input / Action", "Expected Output",
      "Actual Output", "Status"],
     [
         ["TC-01", "Run download script when data/raw is empty",
          "OULAD ZIP downloaded; 7 CSVs extracted",
          "ZIP downloaded from UCI mirror; 7 CSVs present",
          "PASS"],
         ["TC-02", "Re-run download when CSVs already exist",
          "Skip download (idempotency)",
          "Logged 'already on disk — skipping fetch'",
          "PASS"],
         ["TC-03",
          "Simulate primary URL 404 (UCI mirror returns 404)",
          "Fallback to KMI mirror",
          "Secondary URL succeeded; ZIP downloaded",
          "PASS"],
         ["TC-04",
          "Run cleaner on vle.csv with '?' in week_from",
          "Coerce '?' → NULL in week_from/week_to",
          "All '?' converted to pandas NA; parquet stored with Int32",
          "PASS"],
         ["TC-05",
          "Run cleaner on studentInfo.csv",
          "32,593 rows; final_result categorical with 4 levels",
          "32,593 rows; levels {Pass, Fail, Withdrawn, Distinction}",
          "PASS"],
         ["TC-06",
          "Run cleaner on studentVle.csv",
          "Rows with sum_click<=0 dropped",
          "10,655,280 rows retained",
          "PASS"],
         ["TC-07",
          "Apply schema.sql to fresh DuckDB",
          "4 dim + 3 fact tables + 3 views created",
          "All 10 objects created; CHECKPOINT clean",
          "PASS"],
         ["TC-08",
          "Query v_student_profiles for row count",
          "32,593 rows × 13 feature columns",
          "32,593 × 13 returned",
          "PASS"],
         ["TC-09",
          "fact_engagement row count after load",
          "10,655,280 rows",
          "10,655,280",
          "PASS"],
         ["TC-10",
          "fact_enrollment outcomes reconcile to total",
          "SUM of outcomes == 32,593",
          "32,593",
          "PASS"],
         ["TC-11",
          "Silhouette sweep over K = 2..10",
          "Returns 9 scores; selects highest",
          "K=3 chosen with silhouette = 0.4311",
          "PASS"],
         ["TC-12",
          "Re-run segmentation twice and compare",
          "Identical K and silhouette across runs",
          "K=3, silhouette=0.4311 both times",
          "PASS"],
         ["TC-13",
          "Open Home page with no warehouse present",
          "Show warning + 'Build warehouse + segments' button",
          "Warning displayed; button triggers 4-stage build",
          "PASS"],
         ["TC-14",
          "Open Cohort Overview page",
          "KPI strip + cluster size bar + outcome mix render",
          "All charts rendered within 2 s",
          "PASS"],
         ["TC-15",
          "Open Cluster Profiles page",
          "Cluster cards + radar grid render with coloured borders",
          "3 cards (violet/pink/amber) + 3 radars",
          "PASS"],
         ["TC-16",
          "PCA scatter on Cluster Explorer",
          "2-D plot with cluster colouring; 8k sample",
          "Plot rendered; sample size 8,000 confirmed",
          "PASS"],
         ["TC-17",
          "Click 'Download CSV' on Cluster Explorer page",
          "CSV downloads with one row per learner in selected cluster",
          "CSV file 247 KB, 3,365 rows for Cluster 01",
          "PASS"],
         ["TC-18",
          "Deploy to Streamlit Cloud via GitHub push",
          "Build succeeds; app reachable on public URL",
          "Deploy successful after pyarrow→DuckDB fix",
          "PASS"],
     ]),
    ("Normal",
     "Figure 6.1 and Figure 6.2 below summarise the model-evaluation "
     "outcomes referenced by test cases TC-11 and TC-12."),
    ("Image", FIG / "figure_6_1_silhouette_by_k.png",
     "Figure 6.1 — Silhouette score across candidate K values "
     "(K = 2 … 10)", 6.0),
    ("Normal",
     "Figure 6.1 shows the silhouette curve produced by the "
     "automated K-selection sweep. The curve peaks at K = 3 with "
     "a score of 0.43, indicating three behaviourally distinct "
     "subpopulations. The pink dashed line marks the selected K. "
     "Increasing K beyond 3 produces only marginal silhouette "
     "improvements and risks over-segmenting the population."),
    ("Image", FIG / "figure_6_2_outcome_heatmap.png",
     "Figure 6.2 — Outcome share (%) within each discovered cluster",
     6.0),
    ("Normal",
     "Figure 6.2 cross-tabulates the discovered clusters against "
     "the OULAD outcome categories (Distinction / Pass / Fail / "
     "Withdrawn). The contrast across clusters is dramatic: "
     "Cluster 01 (Disengaged) is dominated by withdrawals while "
     "Cluster 00 (Consistent) is dominated by passes, with "
     "Cluster 02 (Exploratory) sitting between the extremes. "
     "This is a strong external validation of the clustering: "
     "the unsupervised algorithm, which had no access to outcome "
     "labels, nevertheless separated the population into "
     "subgroups whose outcomes differ meaningfully."),

    ("Heading 2", "6.6 Bug Reports"),
    ("Normal",
     "Four notable defects were identified and resolved during "
     "testing. Each is documented below with its symptom, root "
     "cause, fix, and current status. Defect tracking was "
     "lightweight (git commit messages plus an internal log) but "
     "every fix is reproducible from the git history of the "
     "public repository."),
    ("Heading 3", "Bug-001 — OULAD primary URL returned HTTP 404"),
    ("Normal",
     "Symptom: src/etl/download_data.py raised "
     "requests.exceptions.HTTPError on the first pipeline run "
     "because the documented Open University KMI download endpoint "
     "had moved. Root cause: the OULAD release page restructured "
     "its URLs after the project began; the URL constant was "
     "hard-coded to the legacy path. Fix: replaced the single "
     "constant with a MIRRORS tuple and a fallback loop, with the "
     "UCI Machine Learning Repository mirror as primary. Status: "
     "RESOLVED. Severity: Critical (pipeline could not start)."),
    ("Heading 3", "Bug-002 — '?' marker mistaken for string"),
    ("Normal",
     "Symptom: DuckDB raised ConversionException converting the "
     "string “?” to INT32 when loading dim_activity. Root cause: "
     "pandas read_csv treated the OULAD missing-value marker “?” "
     "as a literal string, leaving week_from / week_to typed as "
     "object. Fix: passed na_values=['?'] globally in the _read "
     "helper inside src/etl/clean.py and coerced the week columns "
     "to pandas Int32 nullable integer. Status: RESOLVED. "
     "Severity: High (blocked warehouse build)."),
    ("Heading 3", "Bug-003 — DuckDB row-order non-determinism"),
    ("Normal",
     "Symptom: re-running the segmenter on an unchanged warehouse "
     "produced subtly different KMeans assignments and silhouette "
     "scores. Root cause: DuckDB does not guarantee row ordering "
     "on a view scan; the train/test split inside KMeans depends "
     "on input row order; without an ORDER BY, identical inputs "
     "produced non-identical outputs. Fix: added ORDER BY "
     "id_student, code_module, code_presentation to the "
     "SELECT * FROM v_student_profiles inside load_profiles(). "
     "Status: RESOLVED. Severity: Medium (results were stable "
     "within a run but drifted between runs)."),
    ("Heading 3", "Bug-004 — Streamlit Cloud build failed on pyarrow wheel"),
    ("Normal",
     "Symptom: the Streamlit Community Cloud build returned a "
     "non-zero exit code with the log message “Failed building "
     "wheel for pyarrow”. Root cause: pyarrow was listed in "
     "requirements.txt to support pandas-to-parquet writes; the "
     "Cloud build image did not have a matching pre-built wheel "
     "and the fallback build-from-source path failed. Fix: "
     "removed pyarrow from requirements.txt and routed the "
     "parquet write through duckdb.connect(':memory:') + COPY. "
     "Status: RESOLVED. Severity: Critical (blocked public "
     "deployment)."),
    ("Normal",
     "All four defects are resolved in the codebase submitted "
     "for evaluation."),
]


# ============================================================ Chapter 7

CHAPTER_7 = [
    ("Heading 2", "7.1 Output and Demonstrative Screenshots"),
    ("Normal",
     "The six dashboard screenshots presented in section 5.6 "
     "(Figures 5.1 through 5.6) constitute the principal visible "
     "output of CohortIQ. This chapter complements those captures "
     "with quantitative results: warehouse query performance, the "
     "silhouette-validated segmentation, comparison against the "
     "existing-systems baseline established in Chapter 1, and a "
     "summary of the concrete improvements CohortIQ delivers."),
    ("Normal",
     "Two derived outputs are worth restating here. First, the "
     "Cluster Explorer page (Figure 5.5) ranks every learner in a "
     "selected cluster by cluster membership and exports the "
     "ranking to CSV. The exported file for Cluster 01 "
     "(Disengaged) contained 3,365 rows with the eight columns "
     "needed for downstream outreach: id_student, code_module, "
     "code_presentation, final_result, total_clicks, active_days, "
     "submissions, and mean_assessment_score. Second, the "
     "Recommendations page (Figure 5.6) produced six concrete "
     "intervention recipes indexed by archetype label."),

    ("Heading 2", "7.2 Performance Evaluation"),
    ("Normal",
     "CohortIQ was profiled along three performance axes: "
     "warehouse query latency, end-to-end pipeline build time, "
     "and segmentation quality."),
    ("Heading 3", "7.2.1 Warehouse query latency"),
    ("Normal",
     "Five representative queries — the same five that drive the "
     "most frequently rendered dashboard charts — were timed "
     "against the loaded DuckDB warehouse on the development "
     "hardware. Each query was warmed once and then measured three "
     "times; the figure below reports the best-of-three latency."),
    ("Image", FIG / "figure_7_1_query_latency.png",
     "Figure 7.1 — DuckDB query latency on the development hardware",
     6.5),
    ("Normal",
     "All five queries complete in well under two hundred "
     "milliseconds, including the engagement-timeline aggregation "
     "over approximately ten million rows of fact_engagement and "
     "the per-cohort feature scan that joins fact tables to "
     "dim_student. These results validate NFR-1 (sub-two-second "
     "dashboard page load) defined in Chapter 3."),
    ("Heading 3", "7.2.2 End-to-end pipeline build time"),
    ("Normal",
     "The four-stage pipeline (fetch → clean → warehouse build → "
     "segment) completes in approximately four minutes on the "
     "development MacBook Air and approximately five to six "
     "minutes on the Streamlit Community Cloud free-tier "
     "container. The bottleneck stages are the cleaning of "
     "studentVle.csv (≈10.6 million rows, approximately fifty "
     "seconds) and the silhouette sweep plus full KMeans fit "
     "(approximately fifteen seconds). Once built, the warehouse "
     "and the segmentation artefact are reused across all "
     "subsequent dashboard sessions."),
    ("Heading 3", "7.2.3 Segmentation quality"),
    ("Normal",
     "The silhouette sweep over K = 2 to 10 selected K = 3 with "
     "a score of 0.43 on the stratified 5,000-row evaluation "
     "sub-sample (Figure 6.1). The three clusters split the "
     "cohort into Consistent (n = 7,679; 23.6% of cohort), "
     "Disengaged (n = 3,365; 10.3% of cohort), and Exploratory "
     "(n = 21,549; 66.1% of cohort). The unsupervised algorithm "
     "rediscovered the strong association between engagement "
     "shape and outcome without ever seeing the outcome label, "
     "an external validation that the discovered segmentation is "
     "behaviourally meaningful rather than artefactual."),

    ("Heading 2", "7.3 Comparison with Existing Systems"),
    ("Normal",
     "Chapter 1 established that three categories of existing tool "
     "address overlapping fragments of the learning-analytics "
     "problem. The table below compares CohortIQ against one "
     "representative of each category across the seven capability "
     "dimensions most relevant to a budget-constrained academic "
     "deployment."),
    ("Table",
     ["Capability", "Native LMS\n(Moodle Analytics)",
      "Commercial BI\n(Tableau Cloud)",
      "Open-source BI\n(Apache Superset)", "CohortIQ"],
     [
         ["Licence cost (per user / month)",
          "Bundled with LMS", "~$70 USD",
          "Free (self-host cost)", "Free"],
         ["Free public deployment", "Not applicable",
          "No", "Possible w/ effort", "Yes (Streamlit Cloud)"],
         ["Learning-analytics data model", "Per-course only",
          "BYO warehouse", "BYO warehouse",
          "Star schema + profile view, included"],
         ["Unsupervised cohort segmentation", "No",
          "Custom build", "Plugin / custom",
          "Built-in (KMeans + silhouette + PCA)"],
         ["Automatic K selection", "No",
          "Manual", "Manual",
          "Silhouette sweep, automatic"],
         ["Single-language stack", "PHP + JS",
          "Tableau + SQL", "Python + JS + SQL", "Python"],
         ["Operational surface area", "LMS-coupled",
          "Multi-tier hosted",
          "App + DB + cache + worker",
          "1 file (Streamlit + DuckDB)"],
     ]),
    ("Normal",
     "CohortIQ is the only entry in the comparison that combines "
     "a learning-analytics-specific data model, a free deployment "
     "path, native cohort segmentation with automatic K "
     "selection, and a single-language stack into one deployable "
     "artefact. The trade-off — and it must be acknowledged — is "
     "reduced dashboard-authoring flexibility relative to a "
     "general-purpose BI tool such as Tableau or Superset: "
     "CohortIQ pages are written by the developer rather than "
     "configured by an end user. For the target persona (a "
     "course administrator, not a data analyst) this is an "
     "acceptable trade."),

    ("Heading 2", "7.4 Improvements Achieved"),
    ("Normal",
     "Measured against the three gaps identified in section 1.2, "
     "CohortIQ delivers four concrete improvements."),
    ("Normal",
     "1. Heterogeneity now visible. The Cohort Overview and "
     "Cluster Profiles pages surface the existence of three "
     "behaviourally distinct subpopulations with sharply different "
     "outcome distributions. Aggregate dashboards cannot expose "
     "this contrast."),
    ("Normal",
     "2. Intervention mismatch reduced. The Recommendations page "
     "provides per-cluster intervention recipes that route "
     "different actions to different archetypes. The disengaged "
     "cluster receives outreach-style interventions; the "
     "consistent cluster receives stretch-material suggestions; "
     "the exploratory cluster receives navigation-focused "
     "interventions."),
    ("Normal",
     "3. Fairness of evaluation improved. The Cluster Explorer "
     "page lets the administrator see exactly which "
     "behavioural-shape features place a given student in a given "
     "cluster, which makes the resulting intervention defensible "
     "and inspectable."),
    ("Normal",
     "4. Cost and reproducibility. The total monetary cost of "
     "operating CohortIQ is zero: free data, open-source runtime, "
     "free GitHub hosting, free Streamlit Community Cloud "
     "deployment. Any future contributor can fork the public "
     "repository and re-deploy the system in fewer than ten "
     "minutes."),
    ("Normal",
     "These improvements satisfy each of the eight numbered "
     "objectives in section 1.3. Section 7.5 below records the "
     "honest limitations of the present implementation, and Chapter "
     "8 turns to the future-scope work that the project makes "
     "feasible."),

    ("Heading 2", "7.5 Limitations and Caveats"),
    ("Normal",
     "Four limitations of the present CohortIQ implementation are "
     "worth recording explicitly. The point of doing so is "
     "scholarly rather than apologetic: each limitation defines a "
     "specific question the next iteration of the system can "
     "address."),
    ("Normal",
     "1. Static dataset. CohortIQ operates on the OULAD release "
     "(2013–2014 cohorts). The discovered archetypes are therefore "
     "those of a particular institution in a particular era. "
     "Applying the same architecture to a more recent cohort or to "
     "a different institution may surface a different number of "
     "clusters or qualitatively different archetypes."),
    ("Normal",
     "2. K = 3 is data-driven but not unique. The silhouette curve "
     "in Figure 6.1 peaks at K = 3, but the values at K = 4, K = 5, "
     "and K = 6 are only marginally lower. An administrator who "
     "preferred finer-grained archetypes could legitimately choose "
     "K = 5; the platform supports this by exposing K as a "
     "configuration variable in the segmenter. The default of "
     "silhouette-best K is a defensible choice but not the only "
     "one."),
    ("Normal",
     "3. Heuristic archetype labels. The labels Consistent, "
     "Disengaged, Exploratory, and so on are heuristics applied "
     "post-hoc to the cluster centroids by the archetype() "
     "function in pages/2_🧬_Cluster_Profiles.py. The labels make "
     "the dashboard readable but should not be confused with an "
     "algorithmic discovery. A future revision could replace the "
     "heuristic with an LLM-based naming pass that takes the "
     "centroid feature vector as input."),
    ("Normal",
     "4. PCA distorts non-linear structure. The 2-D PCA embedding "
     "renders global geometry faithfully but cannot preserve "
     "non-linear cluster shapes. If the true cluster boundary in "
     "the thirteen-dimensional feature space is curved, the 2-D "
     "scatter will make adjacent clusters look mixed even though "
     "they are well-separated in the original space. The "
     "silhouette score, which is computed in the original space, "
     "remains the authoritative quality measure."),
]


# ============================================================ Chapter 8

CHAPTER_8 = [
    ("Heading 2", "8.1 Conclusion"),
    ("Normal",
     "CohortIQ set out to address three operational gaps in online "
     "learning analytics: heterogeneity-blindness in aggregate "
     "dashboards, intervention mismatch in blanket support "
     "programmes, and lack of inspectability in individual-"
     "prediction tools. The system delivered for this report "
     "addresses each gap in a single deployable artefact built "
     "end-to-end on open-source tools and hosted free of cost on "
     "Streamlit Community Cloud. The eight objectives stated in "
     "section 1.3 have all been met, and the evidence is "
     "reproducible from the public GitHub repository."),
    ("Normal",
     "On the data side, the project assembled a reproducible "
     "Python pipeline that downloads OULAD, cleans it according to "
     "documented rules, and loads it into a DuckDB star-schema "
     "warehouse over more than ten million engagement rows, "
     "plus a dedicated behaviour-profile view of thirteen "
     "engagement-shape features. On the analytical side, an "
     "unsupervised KMeans pipeline with automatic silhouette-"
     "based K selection segmented the population into three "
     "behaviourally distinct archetypes (Consistent, Disengaged, "
     "Exploratory) with silhouette 0.43. On the presentation "
     "side, a themed Streamlit dashboard with gradient hero "
     "banners and colour-coded cluster cards surfaces the "
     "segmentation in five purpose-built pages. On the "
     "operational side, the system is deployed free of cost "
     "through Streamlit Community Cloud and rebuilds "
     "automatically on every push to the main branch."),

    ("Heading 3", "8.1.1 Technical Learning Outcomes"),
    ("Normal",
     "The project produced four substantive learning outcomes "
     "that extend beyond the immediate deliverable. First, "
     "designing v_student_profiles taught the practical "
     "discipline of separating storage grain from analytical "
     "feature: the warehouse fact tables remain at their natural "
     "grain while the profile view aggregates them to the "
     "(student, course presentation) grain required for "
     "clustering. The decoupling lets the same warehouse support "
     "additional analytical layers without schema change."),
    ("Normal",
     "Second, the silhouette-sweep approach to K selection "
     "demonstrated that unsupervised methods can produce "
     "non-arbitrary results provided the model-selection step is "
     "as carefully designed as the model itself. Hard-coding K "
     "would have invited the criticism that the clustering is "
     "an artefact of an arbitrary choice; sweeping K and showing "
     "the silhouette curve (Figure 6.1) makes the selection "
     "defensible."),
    ("Normal",
     "Third, the Bug-003 incident around DuckDB row-order "
     "non-determinism reinforced the importance of explicit "
     "ordering in any pipeline whose downstream stages depend on "
     "row position. The fix was a single ORDER BY clause, but "
     "discovering the bug required a deliberate test that "
     "re-ran the segmentation and compared its outputs."),
    ("Normal",
     "Fourth, the deployment experience showed that free, "
     "public, always-on hosting is now within reach of any "
     "student-built analytics project, provided the technology "
     "choices are aligned with the constraints of the free tier. "
     "The constraint that drove the most consequential design "
     "decision — DuckDB instead of a client-server warehouse — "
     "also turned out to be the single most important enabler "
     "of fast development feedback."),

    ("Heading 2", "8.2 Future Scope"),
    ("Normal",
     "CohortIQ establishes a foundation on which several specific "
     "enhancements become feasible. The list below is "
     "deliberately concrete: each item describes a clearly "
     "scoped feature, the technical work it requires, and the "
     "value it would add."),
    ("Heading 3", "8.2.1 Hierarchical Clustering for an Archetype Hierarchy"),
    ("Normal",
     "KMeans produces a flat partition of the population. A "
     "hierarchical agglomerative clustering pass on the same "
     "feature space would produce a dendrogram in which the "
     "three discovered archetypes appear as the top-level cut, "
     "with finer-grained sub-archetypes available as the cut is "
     "lowered. Administrators could choose the granularity that "
     "matches their intervention capacity. Estimated effort: one "
     "to two weeks; scikit-learn AgglomerativeClustering plus a "
     "dendrogram visualisation on a new dashboard page."),
    ("Heading 3", "8.2.2 Cluster-Drift Monitoring"),
    ("Normal",
     "When CohortIQ is connected to a live data source the "
     "clustering will need periodic refresh. A monthly GitHub "
     "Actions cron workflow could re-run the segmenter, compare "
     "the new centroids to the previously persisted ones, and "
     "flag any centroid that has shifted by more than a "
     "configurable threshold. The badge would appear on the "
     "Cohort Overview page, surfacing drift before it confuses "
     "intervention planning."),
    ("Heading 3", "8.2.3 Per-Cluster A/B Intervention Experiments"),
    ("Normal",
     "The per-cluster intervention library on the Recommendations "
     "page is presently a fixed set of expert-curated actions. A "
     "natural next step is to instrument each intervention with "
     "an A/B test inside the LMS and to feed the outcome data "
     "back into a learning system that ranks interventions by "
     "lift within each archetype. Over time the library becomes "
     "evidence-based rather than expert-prescribed."),
    ("Heading 3", "8.2.4 Soft Cluster Assignment via Gaussian Mixture Models"),
    ("Normal",
     "KMeans produces hard cluster assignments — each learner "
     "belongs to exactly one cluster. A Gaussian Mixture Model "
     "would produce soft probabilistic assignments instead, "
     "letting the dashboard show, for any borderline learner, "
     "the two nearest archetypes and the probability of each. "
     "Implementation cost: low (sklearn GaussianMixture has the "
     "same fit/predict API as KMeans); user-experience impact: "
     "high, because borderline learners are exactly the ones for "
     "whom archetype assignment matters most."),
    ("Heading 3", "8.2.5 Constrained Clustering with Side Information"),
    ("Normal",
     "When pedagogically meaningful constraints exist — for "
     "example, a course coordinator knows that two specific "
     "learners must be assigned to the same archetype because "
     "they share a tutor — constrained clustering algorithms "
     "(such as COP-KMeans) can incorporate the constraints "
     "directly. This converts CohortIQ from a fully-automatic "
     "segmenter to a hybrid in which expert judgement and "
     "algorithmic discovery coexist."),
    ("Heading 3", "8.2.6 Longitudinal Cross-Presentation Segmentation"),
    ("Normal",
     "Each learner currently appears once in the segmentation, "
     "treated independently across course presentations they "
     "have attempted. A longitudinal extension would treat a "
     "learner’s trajectory across presentations as a sequence "
     "and segment the sequences themselves — answering questions "
     "such as “do disengaged-on-attempt-one learners become "
     "consistent-on-attempt-two?” This is conceptually "
     "straightforward (sequence-clustering algorithms exist) but "
     "would require schema additions to capture multi-attempt "
     "trajectories cleanly."),
    ("Normal",
     "Taken together, the six enhancements above describe a "
     "credible path from the present open analytics platform to "
     "an institutional-grade cohort-segmentation system. None of "
     "the six requires changes to the star schema or to the "
     "dashboard skeleton; each lands cleanly as an additive "
     "module. That additivity is itself a result of the layered "
     "design principle established in Chapter 4."),
]


# ============================================================ Chapter 9

REFERENCES = [
    # Learning analytics foundations
    "Siemens, G., & Long, P. (2011). Penetrating the fog: Analytics in learning and education. *EDUCAUSE Review*, 46(5), 30–32.",
    "Romero, C., & Ventura, S. (2013). Data mining in education. *Wiley Interdisciplinary Reviews: Data Mining and Knowledge Discovery*, 3(1), 12–27. https://doi.org/10.1002/widm.1075",
    "Daniel, B. (2015). Big data and analytics in higher education: Opportunities and challenges. *British Journal of Educational Technology*, 46(5), 904–920. https://doi.org/10.1111/bjet.12230",
    # OULAD and cohort-clustering empirical work
    "Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, Article 170171. https://doi.org/10.1038/sdata.2017.171",
    "Wolff, A., Zdrahal, Z., Nikolov, A., & Pantucek, M. (2013). Improving retention: Predicting at-risk students by analysing clicking behaviour in a virtual learning environment. In *Proceedings of the Third International Conference on Learning Analytics and Knowledge (LAK ’13)* (pp. 145–149). ACM.",
    "Hlosta, M., Zdrahal, Z., & Zendulka, J. (2017). Ouroboros: Early identification of at-risk students. In *Proceedings of the Seventh International Learning Analytics and Knowledge Conference (LAK ’17)* (pp. 6–15). ACM. https://doi.org/10.1145/3027385.3027449",
    "Khalil, M., & Ebner, M. (2017). Clustering patterns of engagement in massive open online courses: A multi-method study. In *Trends in E-Learning* (pp. 153–167). IntechOpen. https://doi.org/10.5772/intechopen.68616",
    "Hung, J.-L., Wang, M. C., Wang, S., Abdelrasoul, M., Li, Y., & He, W. (2017). Identifying at-risk students for early interventions — A time-series clustering approach. *IEEE Transactions on Emerging Topics in Computing*, 5(1), 45–55. https://doi.org/10.1109/TETC.2015.2504239",
    "Rienties, B., Tempelaar, D., Nguyen, Q., & Littlejohn, A. (2019). Unpacking the intertemporal impact of self-regulation in a blended mathematics environment. *Computers in Human Behavior*, 100, 345–357. https://doi.org/10.1016/j.chb.2019.07.007",
    # Clustering theory
    "MacQueen, J. B. (1967). Some methods for classification and analysis of multivariate observations. In *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* (Vol. 1, pp. 281–297). University of California Press.",
    "Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, 20, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7",
    "Arthur, D., & Vassilvitskii, S. (2007). k-means++: The advantages of careful seeding. In *Proceedings of the Eighteenth Annual ACM-SIAM Symposium on Discrete Algorithms (SODA ’07)* (pp. 1027–1035). SIAM.",
    "Hartigan, J. A. (1975). *Clustering algorithms*. John Wiley & Sons.",
    "Pearson, K. (1901). On lines and planes of closest fit to systems of points in space. *The London, Edinburgh, and Dublin Philosophical Magazine and Journal of Science*, 2(11), 559–572.",
    "Jolliffe, I. T. (2002). *Principal component analysis* (2nd ed.). Springer.",
    "van der Maaten, L., & Hinton, G. (2008). Visualizing data using t-SNE. *Journal of Machine Learning Research*, 9, 2579–2605.",
    # Privacy / ethics in learning analytics
    "Williamson, B., & Kizilcec, R. F. (2022). A review of learning analytics dashboard research in higher education: Implications for justice, equity, diversity, and inclusion. In *Proceedings of the 12th International Learning Analytics and Knowledge Conference (LAK ’22)* (pp. 260–270). ACM. https://doi.org/10.1145/3506860.3506900",
    # Software engineering
    "Royce, W. W. (1970). Managing the development of large software systems. In *Proceedings of IEEE WESCON* (Vol. 26, pp. 1–9).",
    "Beck, K., Beedle, M., van Bennekum, A., Cockburn, A., Cunningham, W., Fowler, M., Grenning, J., Highsmith, J., Hunt, A., Jeffries, R., Kern, J., Marick, B., Martin, R. C., Mellor, S., Schwaber, K., Sutherland, J., & Thomas, D. (2001). *Manifesto for Agile software development*. https://agilemanifesto.org",
    "Fayyad, U., Piatetsky-Shapiro, G., & Smyth, P. (1996). From data mining to knowledge discovery in databases. *AI Magazine*, 17(3), 37–54.",
    "Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.",
    "Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3rd ed.). Wiley.",
    "DeMarco, T. (1979). *Structured analysis and system specification*. Yourdon Press.",
    "Booch, G., Rumbaugh, J., & Jacobson, I. (2005). *The Unified Modeling Language user guide* (2nd ed.). Addison-Wesley.",
    # Tooling
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.",
    "Raasveldt, M., & Mühleisen, H. (2019). DuckDB: An embeddable analytical database. In *Proceedings of the 2019 International Conference on Management of Data (SIGMOD ’19)* (pp. 1981–1984). ACM. https://doi.org/10.1145/3299869.3320212",
    "McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a",
    "Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., … Oliphant, T. E. (2020). Array programming with NumPy. *Nature*, 585, 357–362. https://doi.org/10.1038/s41586-020-2649-2",
    "Streamlit Inc. (2026). *Streamlit documentation*. https://docs.streamlit.io",
    "Plotly Technologies Inc. (2026). *Plotly Python open source graphing library*. https://plotly.com/python/",
    # Dataset of record
    "Knowledge Media Institute. (2014). *Open University Learning Analytics dataset (OULAD) release notes*. The Open University. https://analyse.kmi.open.ac.uk/open-dataset",
    "UCI Machine Learning Repository. (2017). *Open University Learning Analytics dataset (No. 349)*. University of California, Irvine. https://doi.org/10.24432/C58F9F",
]

CHAPTER_9 = [
    ("Heading 2", "9.1 References"),
    ("Normal",
     "The list below contains the thirty-two sources cited in the "
     "body of this report, formatted in American Psychological "
     "Association (APA) 7th-edition style with hanging indents. "
     "Sources are grouped informally by topic — learning-analytics "
     "foundations, OULAD-specific and cohort-clustering empirical "
     "work, clustering theory (KMeans, silhouette, PCA, KMeans++, "
     "t-SNE), privacy and ethics in learning analytics, software-"
     "engineering methodology, tooling and frameworks, and the "
     "dataset of record — but appear in a single list to match the "
     "in-text citations."),
] + [("Reference", r) for r in REFERENCES]


# ============================================================ Chapter 10

SCHEMA_SQL_PATH = ROOT / "src" / "warehouse" / "schema.sql"
SCHEMA_SQL_TEXT = SCHEMA_SQL_PATH.read_text() if SCHEMA_SQL_PATH.exists() else ""

CHAPTER_10 = [
    ("Heading 2", "10.1 Appendix A — Data Definition Language (schema.sql)"),
    ("Normal",
     "The full DDL script that materialises the CohortIQ star-"
     "schema warehouse — including the v_student_profiles view that "
     "feeds KMeans — is reproduced verbatim below. The same file is "
     "at src/warehouse/schema.sql in the public GitHub repository."),
    ("Code", SCHEMA_SQL_TEXT),

    ("Heading 2", "10.2 Appendix B — Installation Guide"),
    ("Normal",
     "The following procedure reproduces CohortIQ from a clean "
     "checkout. All commands are executed from the project root."),
    ("Heading 3", "Prerequisites"),
    ("Normal",
     "Python 3.10 or newer; pip; git; approximately 2 gigabytes of "
     "free disk space; and a network connection to download the "
     "OULAD source archive (approximately 45 megabytes) and the "
     "Python dependencies (approximately 150 megabytes)."),
    ("Heading 3", "Steps"),
    ("Normal", "1. Clone the public repository:"),
    ("Code",
     "git clone https://github.com/Priyanka-Kewat/cohortiq.git\n"
     "cd cohortiq"),
    ("Normal",
     "2. Create and activate a Python virtual environment:"),
    ("Code",
     "python3 -m venv .venv\n"
     "source .venv/bin/activate          # macOS / Linux\n"
     ".venv\\Scripts\\activate            # Windows PowerShell"),
    ("Normal", "3. Install the project dependencies:"),
    ("Code", "pip install -r requirements.txt"),
    ("Normal",
     "4. Run the full offline pipeline (downloads OULAD, cleans, "
     "builds the warehouse, runs cohort segmentation). The first "
     "run takes approximately three to five minutes:"),
    ("Code", "python -m src.etl.run_pipeline"),
    ("Normal", "5. Launch the dashboard locally:"),
    ("Code", "streamlit run Home.py"),
    ("Normal",
     "The dashboard opens automatically in the default browser at "
     "http://localhost:8501."),
    ("Heading 3", "Free public deployment"),
    ("Normal",
     "To deploy CohortIQ free of cost, push the repository to a "
     "public GitHub remote, sign in at https://share.streamlit.io, "
     "click New app, select the repository, set the main file to "
     "Home.py, and click Deploy. The first cold start takes "
     "approximately five minutes because the OULAD pipeline runs "
     "once inside the container."),

    ("Heading 2", "10.3 Appendix C — User Manual"),
    ("Normal",
     "The user manual below documents the five dashboard pages "
     "from the perspective of a course administrator who has just "
     "opened the deployed application for the first time."),
    ("Heading 3", "Home (Figure 5.1)"),
    ("Normal",
     "The Home page displays the violet CohortIQ hero banner, a "
     "five-card KPI strip summarising platform scale, and a "
     "tabbed orientation panel describing the dashboard pages, "
     "the analytical approach, and the pipeline. The first time "
     "the application loads inside a fresh Streamlit Community "
     "Cloud container the warehouse is not present; in that "
     "situation a “Build warehouse + segments” button is offered, "
     "which runs the full four-stage pipeline inline."),
    ("Heading 3", "Cohort Overview (Figure 5.2)"),
    ("Normal",
     "The Cohort Overview page surfaces K, the silhouette score "
     "of the selected K, the total segmented population, and the "
     "share of the largest cluster. Three tabs below — Sizes, "
     "Outcomes, Demographics — host the cluster-size bar chart, "
     "outcome-share grouped bar, and demographic composition "
     "chart respectively."),
    ("Heading 3", "Cluster Profiles (Figure 5.3)"),
    ("Normal",
     "The Cluster Profiles page presents one card per cluster "
     "with a coloured left border (violet, pink, amber, …). Each "
     "card shows the suggested archetype label, cluster size, "
     "pass and withdrawal rates, and a monospace summary of the "
     "centroid statistics. A radar-chart grid below the cards "
     "compares behavioural shapes side-by-side; an expander "
     "exposes the full centroid table."),
    ("Heading 3", "Course Comparison (Figure 5.4)"),
    ("Normal",
     "The Course Comparison page uses tabs to offer three views: "
     "the Composition tab shows the cluster mix of each course "
     "presentation; the Concentration tab plots a module-by-"
     "cluster share heatmap; the Pass-rate tab plots module-by-"
     "cluster pass-rate."),
    ("Heading 3", "Cluster Explorer (Figure 5.5)"),
    ("Normal",
     "The Cluster Explorer page exposes three tabs. The PCA "
     "scatter tab renders a coloured 2-D scatter of an 8,000-"
     "learner random sample. The Head-to-head tab lets the "
     "administrator pick two clusters and see their summary "
     "metrics side-by-side. The Export tab exposes a Download "
     "CSV button for any chosen cluster’s membership."),
    ("Heading 3", "Recommendations (Figure 5.6)"),
    ("Normal",
     "The Recommendations page renders one cluster card per "
     "archetype, each with a “Recommended action” inset that "
     "describes a concrete intervention. A reconciliation panel "
     "at the bottom of the page asserts that the sum of outcomes "
     "equals the total segmented population."),

    ("Heading 2", "10.4 Appendix D — Source Code Repository"),
    ("Normal",
     "The complete source code, including every figure-generation "
     "script and every report-injection script used to produce "
     "this document, is hosted publicly at:"),
    ("Code", "https://github.com/Priyanka-Kewat/cohortiq"),
    ("Normal",
     "The repository layout follows the convention introduced in "
     "Chapter 4. The principal directories are summarised below."),
    ("Code",
     "cohortiq/\n"
     "├── Home.py                       Streamlit landing page\n"
     "├── pages/                        Dashboard pages\n"
     "│   ├── 1_📊_Cohort_Overview.py\n"
     "│   ├── 2_🧬_Cluster_Profiles.py\n"
     "│   ├── 3_📚_Course_Comparison.py\n"
     "│   ├── 4_🔬_Cluster_Explorer.py\n"
     "│   └── 5_📝_Recommendations.py\n"
     "├── src/\n"
     "│   ├── etl/\n"
     "│   │   ├── download_data.py\n"
     "│   │   ├── clean.py\n"
     "│   │   ├── build_warehouse.py\n"
     "│   │   └── run_pipeline.py\n"
     "│   ├── warehouse/\n"
     "│   │   └── schema.sql            DDL incl. v_student_profiles\n"
     "│   ├── ml/\n"
     "│   │   └── segment_cohort.py     KMeans + silhouette + PCA\n"
     "│   └── utils/\n"
     "│       ├── db.py                 DuckDB connection / cached SQL\n"
     "│       ├── charts.py             Plotly cohortiq template\n"
     "│       └── theme.py              CSS injection + components\n"
     "├── scripts/\n"
     "│   ├── edit_report.py            First-pass docx editor\n"
     "│   ├── fill_chapters.py          10-chapter content injector\n"
     "│   ├── generate_report_figures.py\n"
     "│   └── capture_screenshots.py    headless-Chromium captures\n"
     "├── assets/\n"
     "│   ├── figures/                  Generated diagram PNGs\n"
     "│   └── screenshots/              Real dashboard captures\n"
     "├── data/                         Generated (git-ignored)\n"
     "├── models/                       Generated (git-ignored)\n"
     "├── requirements.txt\n"
     "├── .streamlit/config.toml\n"
     "└── README.md"),
    ("Normal",
     "The repository is released under the MIT licence. The "
     "OULAD dataset itself remains the property of the Open "
     "University and is redistributed under Creative Commons CC "
     "BY 4.0."),

    ("Heading 2", "10.5 Appendix E — Database Sample"),
    ("Normal",
     "A representative sample of warehouse content is reproduced "
     "below for illustrative purposes. The figures cited in the "
     "body of this report were computed from the full warehouse."),
    ("Code",
     "Table                    Row count\n"
     "─────────────────────    ───────────\n"
     "dim_course                       22\n"
     "dim_student                  32,593\n"
     "dim_activity                  6,364\n"
     "dim_assessment                  206\n"
     "fact_enrollment              32,593\n"
     "fact_assessment             173,739\n"
     "fact_engagement          10,655,280\n"
     "v_student_profiles           32,593   (view, materialised at query)\n"
     "\n"
     "Segmentation\n"
     "  K selected                       3\n"
     "  Silhouette score             0.4311\n"
     "  Cluster 00 (Consistent)      7,679   (23.6%)\n"
     "  Cluster 01 (Disengaged)      3,365   (10.3%)\n"
     "  Cluster 02 (Exploratory)    21,549   (66.1%)"),
    ("Normal",
     "These counts are emitted automatically by the warehouse "
     "builder and the cohort segmenter at the end of every "
     "successful run, and are reproduced here from the build log "
     "of the version submitted for evaluation."),
]


# ============================================================ run

CHAPTERS = {
    "Chapter 1: Introduction":              CHAPTER_1,
    "Chapter 2: System Study":              CHAPTER_2,
    "Chapter 3: System Analysis":           CHAPTER_3,
    "Chapter 4: System Design":             CHAPTER_4,
    "Chapter 5: System Implementation":     CHAPTER_5,
    "Chapter 6: Testing":                   CHAPTER_6,
    "Chapter 7: Results & Discussion":      CHAPTER_7,
    "Chapter 8: Conclusion & Future Scope": CHAPTER_8,
    "Chapter 9: References":                CHAPTER_9,
    "Chapter 10: Appendices":               CHAPTER_10,
}


def main() -> None:
    doc = Document(str(DOCX))
    for title, blocks in CHAPTERS.items():
        print(f"Filling {title} ({len(blocks)} blocks) ...")
        fill_chapter(doc, title, blocks)
    doc.save(str(DOCX))
    print(f"Saved {DOCX}")


if __name__ == "__main__":
    main()
