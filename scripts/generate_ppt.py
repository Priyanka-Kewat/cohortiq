"""Generate the CohortIQ viva presentation.

Produces CohortIQ_Presentation.pptx at the project root.
Widescreen 16:9, violet theme, 24 slides, speaker notes on every content slide.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "assets" / "figures"
SHOT = ROOT / "assets" / "screenshots"
OUT = ROOT / "CohortIQ_Presentation.pptx"

# ---- Palette (CohortIQ violet) ------------------------------------
BRAND = RGBColor(0x7C, 0x3A, 0xED)          # #7C3AED violet 600
BRAND_DARK = RGBColor(0x4C, 0x1D, 0x95)     # #4C1D95 violet 900
INK = RGBColor(0x1F, 0x1B, 0x3A)
MUTED = RGBColor(0x6B, 0x72, 0x80)
BG_LIGHT = RGBColor(0xFA, 0xF7, 0xFF)
ACCENT = RGBColor(0xEC, 0x48, 0x99)         # pink accent (cluster 01)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


# --------------------------------------------------------------- helpers

def new_prs():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def add_textbox(slide, left, top, width, height, text,
                *, size=18, bold=False, colour=INK,
                align=PP_ALIGN.LEFT, italic=False, font="Calibri"):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.text = text
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.runs[0]
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font
    run.font.color.rgb = colour
    return box


def add_bullets(slide, left, top, width, height, bullets,
                *, size=18, colour=INK, spacing=6):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame; tf.word_wrap = True
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {text}"
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(spacing)
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = colour
            run.font.name = "Calibri"
    return box


def add_footer(slide, index, total):
    add_textbox(slide, Inches(12.0), Inches(7.05),
                Inches(1.2), Inches(0.3),
                f"{index} / {total}",
                size=10, colour=MUTED, align=PP_ALIGN.RIGHT)
    add_textbox(slide, Inches(0.4), Inches(7.05),
                Inches(4.5), Inches(0.3),
                "CohortIQ — MCA Project Viva",
                size=10, colour=MUTED, italic=True)


def add_speaker_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def fit_image(slide, path, top, max_w, max_h, *, centre=True, left=None):
    """Insert an image scaled to fit inside a (max_w × max_h) box."""
    from PIL import Image as PILImage
    with PILImage.open(str(path)) as img:
        native_w, native_h = img.size
    ratio = native_w / native_h
    w_emu = max_w
    h_emu = int(w_emu / ratio)
    if h_emu > max_h:
        h_emu = max_h
        w_emu = int(h_emu * ratio)
    if left is None and centre:
        left = int((SLIDE_W - w_emu) / 2)
    return slide.shapes.add_picture(str(path), left, top,
                                     width=w_emu, height=h_emu)


def title_bar(slide, slide_no, title, subtitle=None):
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, Inches(1.2))
    band.fill.solid(); band.fill.fore_color.rgb = BRAND
    band.line.fill.background()
    add_textbox(slide, Inches(0.5), Inches(0.12),
                Inches(1.5), Inches(0.35),
                f"SLIDE {slide_no:02d}",
                size=11, colour=WHITE, bold=True)
    add_textbox(slide, Inches(0.5), Inches(0.42),
                Inches(12), Inches(0.7),
                title, size=28, colour=WHITE, bold=True)
    if subtitle:
        add_textbox(slide, Inches(0.5), Inches(0.92),
                    Inches(12), Inches(0.3),
                    subtitle, size=13, colour=WHITE, italic=True)


# --------------------------------------------------------------- slides

def build():
    prs = new_prs()

    # -------- slide 1: Title
    s = blank_slide(prs)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid(); bg.fill.fore_color.rgb = BRAND_DARK
    bg.line.fill.background()
    accent = s.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(2.9), SLIDE_W, Inches(0.08))
    accent.fill.solid(); accent.fill.fore_color.rgb = ACCENT
    accent.line.fill.background()
    add_textbox(s, Inches(0.7), Inches(0.5),
                Inches(6), Inches(0.4),
                "🧬 CohortIQ", size=22, bold=True, colour=WHITE)
    add_textbox(s, Inches(0.7), Inches(3.2),
                Inches(12), Inches(1.2),
                "CohortIQ", size=64, bold=True, colour=WHITE)
    add_textbox(s, Inches(0.7), Inches(4.4),
                Inches(12), Inches(1.2),
                "A Behavioural Cohort Segmentation Platform\n"
                "for Online Learning Analytics",
                size=26, colour=WHITE)
    add_textbox(s, Inches(0.7), Inches(6.0),
                Inches(12), Inches(0.35),
                "Priyanka Kewat   ·   Enrollment  O24MCA112386",
                size=15, colour=WHITE)
    add_textbox(s, Inches(0.7), Inches(6.35),
                Inches(12), Inches(0.35),
                "Master of Computer Applications  (Online)   ·   "
                "Chandigarh University  (CU Online)",
                size=15, colour=WHITE)
    add_textbox(s, Inches(0.7), Inches(6.70),
                Inches(12), Inches(0.35),
                "Guide:  Vikas Kumar,  Senior Mentor   ·   "
                "Academic Year  2025–2026",
                size=15, colour=WHITE)
    add_speaker_notes(s,
        "Opening pitch: CohortIQ is an unsupervised cohort-"
        "segmentation platform for online learning analytics. It "
        "clusters learners into behavioural archetypes rather than "
        "predicting individual dropout. Say your name, enrollment "
        "number, program, guide name, and academic year.")

    total = 24

    # -------- slide 2: Agenda
    s = blank_slide(prs)
    title_bar(s, 2, "Agenda")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(6),
                [
                    "Background — why cohort segmentation matters",
                    "Problem statement — three gaps in current analytics",
                    "Objectives and scope",
                    "Existing systems and where they fall short",
                    "Proposed system — CohortIQ architecture",
                    "Technology stack and OULAD dataset",
                    "System design — DFDs, star schema, class diagram",
                    "KMeans + silhouette + PCA — the analytical core",
                    "Dashboard walk-through (six real screenshots)",
                    "Testing, results, ethics, and deployment",
                    "Future scope and Q&A",
                ], size=19, spacing=6)
    add_footer(s, 2, total)
    add_speaker_notes(s,
        "Read the agenda quickly. Signals structure to the panel.")

    # -------- slide 3: Background & Motivation
    s = blank_slide(prs)
    title_bar(s, 3, "Background & Motivation",
              "Why we need cohort segmentation, not just averages")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Online learning is now dominant — 300M+ registered "
                    "learners worldwide.",
                    "Every learner produces rich behavioural data — "
                    "clicks, forums, assessments.",
                    "Existing dashboards either report averages "
                    "(too coarse) or score individuals (too narrow).",
                    "Middle ground missing — what kinds of learners "
                    "does this cohort contain, and how does each "
                    "kind behave?",
                    "OULAD (Open University, 2014, CC-BY-4.0) — "
                    "32,593 students, 10M+ click events, ideal for "
                    "cohort-level experiments.",
                    "CohortIQ answers the in-between question using "
                    "unsupervised KMeans clustering.",
                ], size=18)
    add_footer(s, 3, total)
    add_speaker_notes(s,
        "Emphasise the framing: individual prediction vs cohort "
        "segmentation are complementary — one tells you WHO is at "
        "risk, the other tells you WHICH KIND of intervention to "
        "apply.")

    # -------- slide 4: Problem Statement
    s = blank_slide(prs)
    title_bar(s, 4, "Problem Statement",
              "Three operational gaps that motivated CohortIQ")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "1. Heterogeneity-blindness — averages collapse "
                    "a cohort to a few numbers, hiding subgroups "
                    "with dramatically different behaviour.",
                    "2. Intervention mismatch — no mechanism for "
                    "routing the right intervention to the right "
                    "subgroup; blanket outreach is inefficient.",
                    "3. Fairness of evaluation — individual "
                    "prediction ranks students but the rank is "
                    "opaque; administrators need inspectable "
                    "archetypes.",
                    "CohortIQ addresses all three in one deployable, "
                    "free, open-source artefact.",
                ], size=20, spacing=10)
    add_footer(s, 4, total)
    add_speaker_notes(s,
        "Three gaps to remember: heterogeneity-blindness, "
        "intervention mismatch, fairness of evaluation. Each maps "
        "to a specific dashboard capability.")

    # -------- slide 5: Objectives
    s = blank_slide(prs)
    title_bar(s, 5, "Objectives")
    add_bullets(s, Inches(0.7), Inches(1.4),
                Inches(12), Inches(6),
                [
                    "Collect OULAD dataset and document structure "
                    "and licence.",
                    "Clean and validate via reproducible Python "
                    "pipeline.",
                    "Design DuckDB star-schema warehouse with a "
                    "dedicated behaviour-profile view "
                    "(v_student_profiles).",
                    "Segment learners with KMeans, K selected "
                    "automatically by silhouette sweep (K = 2 … 10).",
                    "Project into 2-D via PCA for the Cluster "
                    "Explorer visualisation.",
                    "Build five-page Streamlit dashboard — cluster "
                    "KPIs, radar profiles, comparison, exploration, "
                    "recommendations.",
                    "Deploy free on Streamlit Community Cloud with "
                    "a public URL.",
                    "Validate accuracy through reconciliation and "
                    "document per-archetype recommendations.",
                ], size=17, spacing=5)
    add_footer(s, 5, total)
    add_speaker_notes(s,
        "Eight objectives — same MCA framework as the report. "
        "Objective 4 (KMeans + silhouette) and Objective 5 (PCA) "
        "are the differentiating ones vs. individual-prediction "
        "systems.")

    # -------- slide 6: Scope
    s = blank_slide(prs)
    title_bar(s, 6, "Scope of the Project")
    add_textbox(s, Inches(0.7), Inches(1.4), Inches(5), Inches(0.5),
                "In scope", size=22, bold=True, colour=BRAND_DARK)
    add_bullets(s, Inches(0.7), Inches(2.0),
                Inches(6), Inches(5),
                [
                    "Unsupervised behavioural segmentation using "
                    "KMeans.",
                    "Automatic K selection via silhouette sweep.",
                    "2-D PCA visualisation for human "
                    "interpretation.",
                    "Cluster-level analytics: outcomes, "
                    "demographics, module composition.",
                    "Per-archetype intervention library.",
                    "Free public deployment.",
                ], size=17)
    add_textbox(s, Inches(7.2), Inches(1.4),
                Inches(5), Inches(0.5),
                "Out of scope", size=22, bold=True, colour=BRAND_DARK)
    add_bullets(s, Inches(7.2), Inches(2.0),
                Inches(6), Inches(5),
                [
                    "Real-time ingestion from a live LMS.",
                    "Personally identifiable information handling "
                    "(OULAD is anonymised).",
                    "Supervised individual-student risk "
                    "prediction (complementary tool).",
                    "Content-recommendation engines.",
                    "Multi-tenant or commercial deployment.",
                ], size=17)
    add_footer(s, 6, total)
    add_speaker_notes(s,
        "If asked why not supervised prediction — that's a "
        "complementary tool, not a replacement. Segmentation and "
        "prediction answer different administrative questions.")

    # -------- slide 7: Existing Systems
    s = blank_slide(prs)
    title_bar(s, 7, "Existing Systems — Where They Fall Short")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Native LMS dashboards (Moodle, Canvas) — no "
                    "cross-course segmentation, no clustering.",
                    "Commercial BI (Tableau, Power BI) — can render "
                    "clusters if you compute them elsewhere; "
                    "~$70/user/month licence.",
                    "Open-source BI (Superset, Metabase) — free "
                    "dashboarding but general-purpose; no learning-"
                    "analytics data model, no automatic K selection.",
                    "None combine domain data model + KMeans pipeline "
                    "+ per-cluster recommendations in one deployable "
                    "artefact.",
                    "That integration gap is what CohortIQ closes.",
                ], size=19, spacing=8)
    add_footer(s, 7, total)
    add_speaker_notes(s,
        "Panel may ask 'why not just use Tableau's built-in "
        "clustering?' Answer: Tableau's clustering is a chart-level "
        "convenience — it does not persist an artefact, does not "
        "automate K selection, and does not tie clusters to "
        "structured recommendations.")

    # -------- slide 8: Proposed System
    s = blank_slide(prs)
    title_bar(s, 8, "Proposed System — CohortIQ",
              "Six integrated components on one free stack")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Reproducible ETL pipeline — fetch → clean → "
                    "load warehouse → segment.",
                    "DuckDB star-schema warehouse with dedicated "
                    "v_student_profiles view (13 behaviour-shape "
                    "features).",
                    "scikit-learn KMeans + silhouette + PCA — "
                    "K = 3 selected automatically with silhouette 0.43.",
                    "Themed Streamlit dashboard — gradient hero, "
                    "coloured cluster cards, radar charts.",
                    "Free public deployment on Streamlit Community "
                    "Cloud — CD via GitHub push.",
                    "MIT-licensed, reproducible by any future "
                    "contributor in under 10 minutes.",
                ], size=19, spacing=8)
    add_footer(s, 8, total)
    add_speaker_notes(s,
        "Key numbers to remember: K = 3 selected, silhouette = 0.43, "
        "cluster sizes 23.6% / 10.3% / 66.1%. These will come up "
        "again on the results slides.")

    # -------- slide 9: Technology Stack
    s = blank_slide(prs)
    title_bar(s, 9, "Technology Stack")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Python 3.11 — one language across ETL, "
                    "segmentation, and dashboard.",
                    "DuckDB — embedded columnar OLAP warehouse, "
                    "no server needed.",
                    "pandas — tabular cleaning and feature "
                    "engineering.",
                    "scikit-learn — KMeans, silhouette_score, PCA, "
                    "StandardScaler.",
                    "Streamlit — declarative Python web framework "
                    "with custom-CSS theming.",
                    "Plotly — radar, scatter, heatmap, grouped bar.",
                    "Git + GitHub + Streamlit Community Cloud — "
                    "continuous deployment.",
                ], size=18, spacing=6)
    add_footer(s, 9, total)
    add_speaker_notes(s,
        "If asked 'why DuckDB' — columnar OLAP + no server + "
        "native parquet writer (avoided the pyarrow deployment bug). "
        "If asked 'why scikit-learn instead of PyTorch' — 32k rows "
        "with 13 features is classical-ML territory, not deep "
        "learning.")

    # -------- slide 10: OULAD dataset
    s = blank_slide(prs)
    title_bar(s, 10, "Data Source — OULAD",
              "Open University Learning Analytics Dataset")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Released by Open University KMI (2014) under "
                    "CC-BY-4.0.",
                    "32,593 students, 22 course presentations, 7 modules.",
                    "10.6 million click events in the Virtual Learning "
                    "Environment.",
                    "Complete demographic attributes (age band, "
                    "region, IMD band, prior education, disability).",
                    "Anonymised at source — no personally identifiable "
                    "information.",
                    "Downloaded automatically from UCI ML Repository "
                    "mirror (with fallback to KMI).",
                ], size=18, spacing=6)
    add_footer(s, 10, total)
    add_speaker_notes(s,
        "OULAD is the de facto benchmark for academic learning-"
        "analytics work. Anonymisation and CC-BY-4.0 licence mean "
        "no privacy issues.")

    # -------- slide 11: System Architecture (image)
    s = blank_slide(prs)
    title_bar(s, 11, "System Architecture",
              "Four-layer architecture from source to dashboard")
    fit_image(s, FIG / "figure_3_1_architecture.png",
              top=Inches(1.4), max_w=Inches(12.0), max_h=Inches(5.4))
    add_footer(s, 11, total)
    add_speaker_notes(s,
        "Walk left-to-right: Data source (OULAD) → ETL pipeline "
        "(4 modules including the Segmenter) → Storage layer "
        "(DuckDB + cohort_segments.joblib) → Presentation "
        "(themed Streamlit dashboard).")

    # -------- slide 12: DFD Level 1
    s = blank_slide(prs)
    title_bar(s, 12, "Data Flow Diagram — Level 1",
              "Six processes, four data stores")
    fit_image(s, FIG / "figure_3_3_dfd_level_1.png",
              top=Inches(1.4), max_w=Inches(12.0), max_h=Inches(5.4))
    add_footer(s, 12, total)
    add_speaker_notes(s,
        "Batch processes 1.0-4.0 (Extract, Clean, Load, Segment) "
        "run once at deployment. Interactive processes 5.0 (Serve "
        "Dashboard) and 6.0 (Score & Export) run at request time.")

    # -------- slide 13: Star schema
    s = blank_slide(prs)
    title_bar(s, 13, "Warehouse — Star Schema",
              "3 fact tables + 4 conformed dimensions + v_student_profiles view")
    fit_image(s, FIG / "figure_4_5_star_schema.png",
              top=Inches(1.4), max_w=Inches(12.0), max_h=Inches(5.4))
    add_footer(s, 13, total)
    add_speaker_notes(s,
        "Facts in green: fact_engagement (10.6M rows), "
        "fact_assessment, fact_enrollment. Dimensions at the corners. "
        "The v_student_profiles view (not shown here) is layered on "
        "top and computes the 13 behaviour-shape features that feed "
        "KMeans.")

    # -------- slide 14: Class Diagram
    s = blank_slide(prs)
    title_bar(s, 14, "Class Diagram",
              "Six Python modules as UML classes")
    fit_image(s, FIG / "figure_4_1_class_diagram.png",
              top=Inches(1.4), max_w=Inches(12.0), max_h=Inches(5.4))
    add_footer(s, 14, total)
    add_speaker_notes(s,
        "Six modules. Downloader + Cleaner = ingestion. "
        "WarehouseBuilder = storage. CohortSegmenter = the "
        "distinguishing analytical module — this is where KMeans, "
        "silhouette, and PCA live. DashboardApp + WarehouseAccess "
        "= presentation.")

    # -------- slide 15: The Analytical Core
    s = blank_slide(prs)
    title_bar(s, 15, "The Analytical Core — KMeans + Silhouette + PCA",
              "How CohortIQ discovers behavioural archetypes")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Feature matrix — 13 behaviour-shape features "
                    "(total clicks, active days, click variance, "
                    "content mix, assessment score, submissions, …).",
                    "Standardise — StandardScaler (KMeans is "
                    "distance-based and sensitive to feature scale).",
                    "Sweep K = 2 … 10 — fit KMeans on a stratified "
                    "5k sub-sample, compute silhouette for each K.",
                    "Select K — argmax(silhouette). CohortIQ chose "
                    "K = 3 with silhouette 0.43.",
                    "Fit KMeans(K = 3) on full population, "
                    "n_init = 20 for stability.",
                    "PCA(n_components = 2) — 2-D embedding for the "
                    "Cluster Explorer scatter plot.",
                    "Persist scaler + KMeans + PCA + labels as one "
                    "joblib artefact.",
                ], size=17, spacing=5)
    add_footer(s, 15, total)
    add_speaker_notes(s,
        "This is the money slide for CohortIQ. Practise saying: "
        "'KMeans with automatic K selection via silhouette sweep, "
        "K = 3 chosen with silhouette 0.43, then PCA(2) for the "
        "visualisation.' If asked why K = 3 — the silhouette curve "
        "peaks at K = 3 (next slide).")

    # -------- slide 16: Silhouette curve
    s = blank_slide(prs)
    title_bar(s, 16, "Automatic K Selection — Silhouette Sweep",
              "K = 3 chosen because it maximises silhouette")
    fit_image(s, FIG / "figure_6_1_silhouette_by_k.png",
              top=Inches(1.5), max_w=Inches(6.7), max_h=Inches(5.2),
              centre=False, left=Inches(0.4))
    add_bullets(s, Inches(7.4), Inches(1.6),
                Inches(5.5), Inches(5),
                [
                    "Rousseeuw silhouette (1987) — measures how well "
                    "each point fits its own cluster vs. neighbours.",
                    "Bounded in [−1, +1]; higher is better.",
                    "Curve peaks sharply at K = 3 with score 0.43.",
                    "Marginal improvement beyond K = 3 — over-"
                    "segmentation risk.",
                    "K selection is data-driven, not prescribed — "
                    "defensible in viva.",
                ], size=17, spacing=8)
    add_footer(s, 16, total)
    add_speaker_notes(s,
        "The 5,000-row stratified sub-sample matters — silhouette is "
        "O(N²) memory, evaluating on full 32k rows is slow on a "
        "laptop. The sub-sample preserves cluster structure while "
        "keeping the sweep fast.")

    # -------- slide 17: Clusters Discovered
    s = blank_slide(prs)
    title_bar(s, 17, "Clusters Discovered",
              "Three behaviourally distinct archetypes")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Cluster 00 — Consistent   ·   n = 7,679   ·   "
                    "23.6% of cohort   ·   Pass 87% · Withdraw 3%",
                    "Cluster 01 — Disengaged   ·   n = 3,365   ·   "
                    "10.3% of cohort   ·   Pass  0% · Withdraw 89%",
                    "Cluster 02 — Exploratory ·   n = 21,549 ·   "
                    "66.1% of cohort   ·   Pass 40% · Withdraw 32%",
                    "External validation — the unsupervised algorithm "
                    "rediscovered outcome differences without ever "
                    "seeing the outcome label.",
                    "Archetype labels are heuristics on centroid shape "
                    "— transparent and inspectable.",
                ], size=18, spacing=10)
    add_footer(s, 17, total)
    add_speaker_notes(s,
        "Say the three archetypes clearly: Consistent (23.6% pass "
        "at 87%), Disengaged (10.3% withdraw at 89%), Exploratory "
        "(66.1% pass at 40%). The Disengaged cluster is the primary "
        "intervention target.")

    # -------- slide 18: Dashboard — Home + Overview
    s = blank_slide(prs)
    title_bar(s, 18, "Dashboard — Home & Cohort Overview")
    fit_image(s, SHOT / "cohortiq_1_home.png",
              top=Inches(1.4), max_w=Inches(6.3), max_h=Inches(4.7),
              centre=False, left=Inches(0.4))
    fit_image(s, SHOT / "cohortiq_2_cohort_overview.png",
              top=Inches(1.4), max_w=Inches(6.3), max_h=Inches(4.7),
              centre=False, left=Inches(6.9))
    add_textbox(s, Inches(0.4), Inches(6.25),
                Inches(6.3), Inches(0.5),
                "Home — gradient hero, compact KPI strip, tabbed "
                "orientation",
                size=11, colour=MUTED, italic=True)
    add_textbox(s, Inches(6.9), Inches(6.25),
                Inches(6.3), Inches(0.5),
                "Cohort Overview — K, silhouette, cluster sizes, "
                "outcome mix, demographics",
                size=11, colour=MUTED, italic=True)
    add_footer(s, 18, total)
    add_speaker_notes(s,
        "Note the violet gradient hero banner — that's the "
        "distinctive CohortIQ visual language. The Cohort Overview "
        "page reports K = 3, silhouette 0.43, largest cluster "
        "66.1% at a single glance.")

    # -------- slide 19: Dashboard — Cluster Profiles
    s = blank_slide(prs)
    title_bar(s, 19, "Dashboard — Cluster Profiles",
              "Coloured cluster cards + behavioural radar grid")
    fit_image(s, SHOT / "cohortiq_3_cluster_profiles.png",
              top=Inches(1.4), max_w=Inches(10.0), max_h=Inches(5.4))
    add_footer(s, 19, total)
    add_speaker_notes(s,
        "Each cluster gets a card with a coloured left border "
        "(violet, pink, amber). Pill badge shows CLUSTER 00 / 01 / "
        "02, archetype label, size, pass/withdraw rates, and a "
        "monospace centroid summary. Radar grid below (not visible "
        "in this screenshot) compares behavioural shapes.")

    # -------- slide 20: Dashboard — Course + Explorer
    s = blank_slide(prs)
    title_bar(s, 20, "Dashboard — Course Comparison & Cluster Explorer")
    fit_image(s, SHOT / "cohortiq_4_course_comparison.png",
              top=Inches(1.4), max_w=Inches(6.3), max_h=Inches(4.7),
              centre=False, left=Inches(0.4))
    fit_image(s, SHOT / "cohortiq_5_cluster_explorer.png",
              top=Inches(1.4), max_w=Inches(6.3), max_h=Inches(4.7),
              centre=False, left=Inches(6.9))
    add_textbox(s, Inches(0.4), Inches(6.25),
                Inches(6.3), Inches(0.5),
                "Course Comparison — cluster composition per module "
                "+ pass-rate heatmap",
                size=11, colour=MUTED, italic=True)
    add_textbox(s, Inches(6.9), Inches(6.25),
                Inches(6.3), Inches(0.5),
                "Cluster Explorer — 2-D PCA scatter + head-to-head "
                "+ CSV export",
                size=11, colour=MUTED, italic=True)
    add_footer(s, 20, total)
    add_speaker_notes(s,
        "Course Comparison lets admins see 'which modules attract "
        "the disengaged archetype?' Cluster Explorer's PCA scatter "
        "makes the geometry of the 13-dim space human-readable in "
        "two dimensions.")

    # -------- slide 21: Dashboard — Recommendations + Ethics
    s = blank_slide(prs)
    title_bar(s, 21, "Recommendations & Ethics",
              "Actionable per-cluster interventions + privacy-by-design")
    fit_image(s, SHOT / "cohortiq_6_recommendations.png",
              top=Inches(1.4), max_w=Inches(6.3), max_h=Inches(5.2),
              centre=False, left=Inches(0.4))
    add_bullets(s, Inches(6.9), Inches(1.5),
                Inches(6.2), Inches(5.5),
                [
                    "Per-cluster intervention library — concrete "
                    "actions indexed by archetype label.",
                    "Anonymised at source (OULAD, CC-BY-4.0) — no "
                    "PII processed anywhere.",
                    "Fairness by design — Cohort Overview surfaces "
                    "demographic composition per cluster.",
                    "Cluster-label hygiene — labels frame support, "
                    "not deficiency attribution.",
                    "Reconciliation panel — outcomes sum equals total "
                    "segmented population.",
                ], size=17, spacing=8)
    add_footer(s, 21, total)
    add_speaker_notes(s,
        "Ethics is a real MCA differentiator — most projects skip "
        "this. Mention Williamson & Kizilcec 2022 on algorithmic "
        "accountability in learning analytics.")

    # -------- slide 22: Testing + Deployment
    s = blank_slide(prs)
    title_bar(s, 22, "Testing & Deployment")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Unit tests — cleaner, warehouse loader, "
                    "silhouette sweep.",
                    "Integration test — full ETL + KMeans; verifies "
                    "row counts, silhouette ≥ 0.30.",
                    "System tests — every dashboard page and CSV "
                    "export.",
                    "18 documented test cases, all PASS.",
                    "4 real bugs surfaced and fixed (OULAD URL, '?' "
                    "marker, row-order non-determinism, pyarrow "
                    "wheel).",
                    "Bug-003 — DuckDB row-order non-determinism "
                    "broke reproducibility until ORDER BY was added.",
                    "Deployment — public GitHub repo + Streamlit "
                    "Cloud auto-rebuild on every push.",
                ], size=17, spacing=5)
    add_footer(s, 22, total)
    add_speaker_notes(s,
        "Bug-003 is worth mentioning — the discovery that DuckDB "
        "doesn't guarantee row order without ORDER BY was subtle "
        "and important. The fix was one line, but finding the bug "
        "required a deliberate reproducibility test.")

    # -------- slide 23: Future Scope
    s = blank_slide(prs)
    title_bar(s, 23, "Future Scope",
              "Six concrete enhancements — additive, not disruptive")
    add_bullets(s, Inches(0.7), Inches(1.5),
                Inches(12), Inches(5.6),
                [
                    "Hierarchical clustering — dendrogram with "
                    "sub-archetypes at finer cuts.",
                    "Cluster-drift monitoring — monthly cron flags "
                    "centroid shifts.",
                    "Per-cluster A/B intervention experiments — "
                    "make the recommendation library evidence-based.",
                    "Soft assignments via Gaussian Mixture Models — "
                    "probability of belonging to each cluster.",
                    "Constrained clustering (COP-KMeans) — expert "
                    "judgement + algorithmic discovery.",
                    "Longitudinal cross-presentation segmentation — "
                    "learner trajectories across multiple attempts.",
                ], size=18, spacing=8)
    add_footer(s, 23, total)
    add_speaker_notes(s,
        "Every future-scope item is scoped and named. If asked "
        "'which one first?' — say hierarchical clustering, because "
        "it's the closest extension to the current KMeans pipeline "
        "and adds real explanatory power at low implementation cost.")

    # -------- slide 24: Q&A
    s = blank_slide(prs)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid(); bg.fill.fore_color.rgb = BRAND_DARK
    bg.line.fill.background()
    add_textbox(s, Inches(0.7), Inches(2.7),
                Inches(12), Inches(1.4),
                "Thank you", size=72, bold=True, colour=WHITE,
                align=PP_ALIGN.CENTER)
    add_textbox(s, Inches(0.7), Inches(4.1),
                Inches(12), Inches(0.7),
                "Questions?",
                size=32, colour=WHITE, align=PP_ALIGN.CENTER,
                italic=True)
    add_textbox(s, Inches(0.7), Inches(5.5),
                Inches(12), Inches(0.4),
                "GitHub  ·  github.com/Priyanka-Kewat/cohortiq",
                size=17, colour=WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s, Inches(0.7), Inches(5.9),
                Inches(12), Inches(0.4),
                "Priyanka Kewat   ·   O24MCA112386   ·   "
                "MCA (CU Online)",
                size=15, colour=WHITE, align=PP_ALIGN.CENTER)
    add_speaker_notes(s,
        "Close politely: 'Thank you for your attention — I'm happy "
        "to take questions.' Expect questions on: (a) why "
        "unsupervised vs supervised, (b) why K = 3, (c) how "
        "scalable is KMeans to larger cohorts, (d) fairness "
        "considerations. You have prepared answers for all four.")

    prs.save(str(OUT))
    print(f"wrote {OUT}")
    print(f"total slides: {len(prs.slides)}")


if __name__ == "__main__":
    build()
