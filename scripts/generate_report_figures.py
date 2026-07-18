"""Generate report figures for the CohortIQ MCA report.

Produces PNGs under assets/figures/ for Chapters 3, 4, 6, and 7.
Each figure has a numbered caption suitable for an MCA report.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# ---- CohortIQ palette (matches the dashboard theme) ------------------
BLUE = "#7C3AED"
LIGHT_BLUE = "#EDE9FE"
GREY = "#E5E7EB"
DARK = "#1F1B3A"
WARM = "#FBE0AC"
GREEN = "#C9F0DC"
PINK = "#FBCFE8"


def _save(fig, name: str) -> Path:
    path = OUT / name
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path.relative_to(path.parents[2])}")
    return path


def _box(ax, xy, w, h, label, color=LIGHT_BLUE, edge=DARK,
         fontsize=10, bold=False):
    ax.add_patch(FancyBboxPatch(
        xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
        linewidth=1.3, edgecolor=edge, facecolor=color,
    ))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, label,
            ha="center", va="center", fontsize=fontsize,
            fontweight="bold" if bold else "normal", color=DARK)


def _arrow(ax, start, end, style="->", color=DARK, lw=1.3,
           curve=0.0, linestyle="-"):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle=style,
        mutation_scale=14, linewidth=lw, color=color,
        connectionstyle=f"arc3,rad={curve}",
        linestyle=linestyle,
    ))


# =========================== Figure 3.1: Architecture =================

def figure_3_1_architecture() -> None:
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis("off")
    ax.text(6, 7.6, "CohortIQ — High-Level System Architecture",
            ha="center", fontsize=14, fontweight="bold", color=DARK)

    ax.text(0.3, 6.8, "1.  Data Source Layer",
            fontsize=11, fontweight="bold", color=BLUE)
    _box(ax, (0.5, 5.4), 11, 1.1,
         "Open University Learning Analytics Dataset (OULAD)  •  CC BY 4.0  "
         "•  32,593 students  •  7 modules  •  10M+ click events",
         color=WARM, fontsize=10)

    ax.text(0.3, 4.9, "2.  ETL Pipeline (Python)",
            fontsize=11, fontweight="bold", color=BLUE)
    _box(ax, (0.5, 3.8), 2.5, 0.9, "Downloader\n(requests + zipfile)",
         color=LIGHT_BLUE)
    _box(ax, (3.3, 3.8), 2.5, 0.9, "Cleaner\n(pandas)",
         color=LIGHT_BLUE)
    _box(ax, (6.1, 3.8), 2.5, 0.9, "Loader\n(DuckDB COPY)",
         color=LIGHT_BLUE)
    _box(ax, (8.9, 3.8), 2.6, 0.9, "Segmenter\n(KMeans + PCA)",
         color=LIGHT_BLUE)
    _arrow(ax, (3.0, 4.25), (3.3, 4.25))
    _arrow(ax, (5.8, 4.25), (6.1, 4.25))
    _arrow(ax, (8.6, 4.25), (8.9, 4.25))

    ax.text(0.3, 3.3, "3.  Storage Layer",
            fontsize=11, fontweight="bold", color=BLUE)
    _box(ax, (0.5, 2.0), 7.4, 1.1,
         "DuckDB Warehouse  (star schema + v_student_profiles)\n"
         "fact_engagement  •  fact_assessment  •  fact_enrollment\n"
         "+ dim_student / dim_course / dim_activity / dim_assessment",
         color=GREEN, fontsize=9)
    _box(ax, (8.2, 2.0), 3.3, 1.1,
         "Segmentation Artifact\ncohort_segments.joblib",
         color=GREEN, fontsize=10)

    ax.text(0.3, 1.5, "4.  Presentation Layer",
            fontsize=11, fontweight="bold", color=BLUE)
    _box(ax, (0.5, 0.3), 11, 0.9,
         "Streamlit Dashboard  —  Home  •  Cohort Overview  •  Cluster "
         "Profiles  •  Course Comparison  •  Cluster Explorer  •  "
         "Recommendations",
         color=LIGHT_BLUE, fontsize=10)

    _arrow(ax, (6, 5.4), (6, 4.7))
    _arrow(ax, (4.0, 3.8), (4.0, 3.1))
    _arrow(ax, (10.2, 3.8), (9.85, 3.1))
    _arrow(ax, (4.0, 2.0), (4.0, 1.2))
    _arrow(ax, (9.85, 2.0), (8, 1.2))

    _save(fig, "figure_3_1_architecture.png")


# =========================== Figure 3.2: DFD Level 0 ==================

def figure_3_2_dfd_level_0() -> None:
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")
    ax.text(6, 5.5, "Figure 3.2 — DFD Level 0  (Context Diagram)",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    _box(ax, (0.3, 2.4), 2.0, 1.2, "OULAD\nData Source",
         color=WARM, fontsize=11, bold=True)
    _box(ax, (9.7, 2.4), 2.0, 1.2, "Course\nAdministrator",
         color=WARM, fontsize=11, bold=True)

    proc = FancyBboxPatch(
        (4.4, 2.1), 3.2, 1.8,
        boxstyle="round,pad=0.05,rounding_size=0.4",
        linewidth=1.5, edgecolor=DARK, facecolor=LIGHT_BLUE,
    )
    ax.add_patch(proc)
    ax.text(6.0, 3.4, "0", ha="center", fontsize=12,
            fontweight="bold", color=DARK)
    ax.text(6.0, 2.7, "CohortIQ\nPlatform",
            ha="center", fontsize=12, fontweight="bold", color=DARK)

    _arrow(ax, (2.3, 3.0), (4.4, 3.0))
    ax.text(3.35, 3.15, "Raw OULAD CSVs",
            ha="center", fontsize=10, color=DARK)

    _arrow(ax, (7.6, 3.5), (9.7, 3.5))
    ax.text(8.65, 3.65, "Cluster KPIs  •  Charts",
            ha="center", fontsize=10, color=DARK)
    _arrow(ax, (7.6, 2.7), (9.7, 2.7))
    ax.text(8.65, 2.85, "Cluster membership CSV",
            ha="center", fontsize=10, color=DARK)

    _arrow(ax, (9.7, 2.0), (7.6, 2.4), curve=0.15)
    ax.text(8.65, 1.85, "Demographic & module filters",
            ha="center", fontsize=10, color=DARK)

    _save(fig, "figure_3_2_dfd_level_0.png")


# =========================== Figure 3.3: DFD Level 1 ==================

def figure_3_3_dfd_level_1() -> None:
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14); ax.set_ylim(0, 9); ax.axis("off")
    ax.text(7, 8.6, "Figure 3.3 — DFD Level 1  (Decomposed View)",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    _box(ax, (0.3, 6.7), 1.7, 0.9, "OULAD",
         color=WARM, fontsize=11, bold=True)

    proc_y = 6.5; proc_h = 1.2
    procs = [
        (2.6, "1.0  Extract"),
        (5.4, "2.0  Clean &\n        Transform"),
        (8.2, "3.0  Load to\n        Warehouse"),
        (11.0, "4.0  Segment\n        (KMeans + PCA)"),
    ]
    for x, label in procs:
        _box(ax, (x, proc_y), 2.4, proc_h, label,
             color=LIGHT_BLUE, fontsize=10)

    _arrow(ax, (2.0, 7.1), (2.6, 7.1))
    _arrow(ax, (5.0, 7.1), (5.4, 7.1))
    _arrow(ax, (7.8, 7.1), (8.2, 7.1))
    _arrow(ax, (10.6, 7.1), (11.0, 7.1))

    store_y = 4.6; store_h = 0.7
    stores = [
        (2.6, 2.4, "D1:  data/raw  (CSVs)"),
        (5.4, 2.4, "D2:  data/processed  (parquet)"),
        (8.2, 2.4, "D3:  warehouse.duckdb"),
        (11.0, 2.4, "D4:  cohort_segments.joblib"),
    ]
    for x, w, lbl in stores:
        ax.plot([x, x + w], [store_y + store_h, store_y + store_h],
                color=DARK, lw=1.3)
        ax.plot([x, x + w], [store_y, store_y], color=DARK, lw=1.3)
        ax.plot([x, x], [store_y, store_y + store_h], color=DARK, lw=1.3)
        ax.text(x + w / 2, store_y + store_h / 2, lbl,
                ha="center", va="center", fontsize=10, color=DARK)

    for x in [3.8, 6.6, 9.4, 12.2]:
        _arrow(ax, (x, 6.5), (x, 5.3))

    dash_y = 2.7; dash_h = 1.2
    _box(ax, (4.8, dash_y), 2.6, dash_h, "5.0  Serve\n        Dashboard",
         color=LIGHT_BLUE, fontsize=10)
    _box(ax, (8.4, dash_y), 2.6, dash_h, "6.0  Score &\n        Export",
         color=LIGHT_BLUE, fontsize=10)

    _arrow(ax, (6.6, 4.6), (6.1, 3.9))
    _arrow(ax, (9.4, 4.6), (9.4, 3.9))
    _arrow(ax, (12.2, 4.6), (10.4, 3.9))

    _box(ax, (0.3, 1.1), 2.0, 0.9, "Course\nAdministrator",
         color=WARM, fontsize=10, bold=True)

    _arrow(ax, (2.3, 1.9), (4.8, 2.95))
    ax.text(3.0, 2.55, "filters / clicks", fontsize=9, color=DARK)
    _arrow(ax, (4.8, 3.25), (2.3, 1.7), curve=-0.15)
    ax.text(3.0, 2.05, "Cluster KPIs / charts", fontsize=9, color=DARK)

    _arrow(ax, (7.4, 3.3), (8.4, 3.3))
    ax.text(7.9, 3.45, "selected cluster", fontsize=9, color=DARK)

    _arrow(ax, (8.4, 2.95), (2.3, 1.5), curve=-0.20)
    ax.text(5.3, 1.6, "Cluster membership CSV",
            fontsize=9, color=DARK)

    _save(fig, "figure_3_3_dfd_level_1.png")


# =========================== Figure 3.4: Use Case =====================

def figure_3_4_use_case() -> None:
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 11); ax.set_ylim(0, 7); ax.axis("off")
    ax.text(5.5, 6.6, "Figure 3.4 — Use Case Diagram",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    ax.add_patch(mpatches.Rectangle((2.8, 0.6), 6.0, 5.4,
                                      linewidth=1.3, edgecolor=DARK,
                                      facecolor="#FAFBFD"))
    ax.text(5.8, 6.05, "CohortIQ System", fontsize=11,
            fontweight="bold", color=DARK, ha="center")

    def stickman(x, y, label):
        ax.add_patch(plt.Circle((x, y + 0.55), 0.15, edgecolor=DARK,
                                  facecolor="white", linewidth=1.3))
        ax.plot([x, x], [y + 0.40, y - 0.10], color=DARK, lw=1.3)
        ax.plot([x - 0.30, x + 0.30], [y + 0.20, y + 0.20],
                color=DARK, lw=1.3)
        ax.plot([x, x - 0.20], [y - 0.10, y - 0.45], color=DARK, lw=1.3)
        ax.plot([x, x + 0.20], [y - 0.10, y - 0.45], color=DARK, lw=1.3)
        ax.text(x, y - 0.65, label, ha="center", fontsize=10,
                fontweight="bold", color=DARK)

    stickman(1.4, 4.5, "Course\nAdministrator")
    stickman(9.7, 4.5, "ETL\nPipeline\n<<system>>")

    cases = [
        (4.5, 5.3, "View Cohort Overview"),
        (4.5, 4.5, "Inspect Cluster\nProfiles"),
        (4.5, 3.7, "Compare Across\nCourses"),
        (4.5, 2.9, "Explore Clusters\n(PCA scatter)"),
        (4.5, 2.1, "Export Cluster\nMembership"),
        (4.5, 1.3, "Review Cohort\nRecommendations"),
        (7.4, 5.3, "Download OULAD"),
        (7.4, 4.5, "Clean Data"),
        (7.4, 3.7, "Build Warehouse"),
        (7.4, 2.9, "Segment (KMeans)"),
    ]
    for x, y, label in cases:
        ax.add_patch(mpatches.Ellipse((x, y), 2.4, 0.7,
                                        linewidth=1.2, edgecolor=DARK,
                                        facecolor=LIGHT_BLUE))
        ax.text(x, y, label, ha="center", va="center",
                fontsize=9, color=DARK)
        if x == 4.5:
            ax.plot([1.4 + 0.30, x - 1.2], [4.5, y], color=DARK, lw=0.8)
        else:
            ax.plot([9.7 - 0.30, x + 1.2], [4.5, y], color=DARK, lw=0.8)

    _save(fig, "figure_3_4_use_case.png")


# =========================== Figure 4.1: Class Diagram ================

def figure_4_1_class_diagram() -> None:
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14); ax.set_ylim(0, 9); ax.axis("off")
    ax.text(7, 8.6,
            "Figure 4.1 — Class Diagram  (Python modules as UML classes)",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    def umlclass(x, y, w, h, name, attrs, ops, color=LIGHT_BLUE):
        ax.add_patch(mpatches.Rectangle((x, y), w, h, linewidth=1.3,
                                          edgecolor=DARK, facecolor=color))
        name_h = 0.5
        ax.add_patch(mpatches.Rectangle((x, y + h - name_h), w, name_h,
                                          linewidth=1.3, edgecolor=DARK,
                                          facecolor="#C4B5FD"))
        ax.text(x + w / 2, y + h - name_h / 2, name,
                ha="center", va="center", fontweight="bold", fontsize=10)
        attr_h = 0.32 * len(attrs)
        for i, a in enumerate(attrs):
            ax.text(x + 0.1, y + h - name_h - 0.25 - i * 0.30, "− " + a,
                    fontsize=8.5, color=DARK, va="center")
        sep_y = y + h - name_h - attr_h - 0.10
        ax.plot([x, x + w], [sep_y, sep_y], color=DARK, lw=1.0)
        for i, op in enumerate(ops):
            ax.text(x + 0.1, sep_y - 0.25 - i * 0.30, "+ " + op,
                    fontsize=8.5, color=DARK, va="center")

    umlclass(0.3, 5.6, 4.0, 2.6, "Downloader",
             ["MIRRORS : list[str]", "RAW : Path", "ARCHIVE : Path"],
             ["_have_all_csvs() : bool",
              "fetch() : None",
              "main() : int"])
    umlclass(4.8, 5.6, 4.4, 2.6, "Cleaner",
             ["RAW : Path", "PROC : Path",
              "PIPELINE : dict[str, fn]"],
             ["_read(name) : DataFrame",
              "_dump_parquet(df, path) : None",
              "students() : DataFrame",
              "vle_activity() : DataFrame",
              "main() : int"])
    umlclass(9.7, 5.6, 4.0, 2.6, "WarehouseBuilder",
             ["PROC : Path", "DB : Path", "SCHEMA_SQL : Path"],
             ["loader(table, parquet, cols)",
              "main() : int"])

    umlclass(0.3, 2.7, 4.0, 2.6, "CohortSegmenter",
             ["FEATURES : list[str]",
              "K_RANGE : range(2,11)",
              "SUBSAMPLE_FOR_SIL : 5000"],
             ["load_profiles() : DataFrame",
              "sweep_k(Xs) : dict",
              "main() : int"])
    umlclass(4.8, 2.7, 4.4, 2.6, "DashboardApp",
             ["pages : list[Page]",
              "theme : injected CSS"],
             ["render_home() : None",
              "render_cohort_overview() : None",
              "render_cluster_profiles() : None",
              "render_course_comparison() : None",
              "render_cluster_explorer() : None"])
    umlclass(9.7, 2.7, 4.0, 2.6, "WarehouseAccess",
             ["DB_PATH : Path",
              "connection : DuckDBConn"],
             ["sql(query) : DataFrame",
              "list_courses() : DataFrame",
              "warehouse_stats() : dict"])

    _arrow(ax, (4.3, 6.9), (4.8, 6.9))
    ax.text(4.55, 7.05, "feeds", ha="center", fontsize=8, color=DARK)
    _arrow(ax, (9.2, 6.9), (9.7, 6.9))
    ax.text(9.45, 7.05, "feeds", ha="center", fontsize=8, color=DARK)
    _arrow(ax, (11.7, 5.6), (11.7, 5.3))
    ax.text(11.7, 5.45, "reads from", ha="center",
            fontsize=8, color=DARK)
    _arrow(ax, (2.3, 5.6), (2.3, 5.3))
    _arrow(ax, (9.7, 4.0), (9.2, 4.0))
    ax.text(9.45, 4.15, "queried by", ha="center",
            fontsize=8, color=DARK)
    _arrow(ax, (4.3, 4.0), (4.8, 4.0))
    ax.text(4.55, 4.15, "loaded by", ha="center",
            fontsize=8, color=DARK)

    _save(fig, "figure_4_1_class_diagram.png")


# =========================== Figure 4.2: Sequence =====================

def figure_4_2_sequence_diagram() -> None:
    fig, ax = plt.subplots(figsize=(13, 9))
    ax.set_xlim(0, 13); ax.set_ylim(0, 9); ax.axis("off")
    ax.text(6.5, 8.6,
            "Figure 4.2 — Sequence Diagram  "
            "(Cluster-Exploration Flow)",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    actors = [
        (1.2, "Administrator"),
        (3.6, "Streamlit\nDashboard"),
        (6.2, "Segmentation\nArtifact (joblib)"),
        (9.0, "v_student_profiles\n(view)"),
        (11.6, "DuckDB\nWarehouse"),
    ]
    for x, name in actors:
        ax.add_patch(mpatches.Rectangle((x - 0.9, 7.5), 1.8, 0.6,
                                          linewidth=1.3, edgecolor=DARK,
                                          facecolor=LIGHT_BLUE))
        ax.text(x, 7.8, name, ha="center", va="center",
                fontsize=9, fontweight="bold", color=DARK)
        ax.plot([x, x], [7.5, 0.6], color=DARK, lw=0.8, linestyle="--")

    messages = [
        (1.2, 3.6, 7.0, "1. open Cluster Explorer", True),
        (3.6, 6.2, 6.5, "2. load joblib (scaler + KMeans + PCA + labels)",
         True),
        (6.2, 3.6, 6.0, "3. profiles_with_cluster DataFrame", False),
        (3.6, 11.6, 5.5, "4. SELECT centroids & demographics", True),
        (11.6, 9.0, 5.0, "5. read v_student_profiles", True),
        (9.0, 11.6, 4.5, "6. profile rows", False),
        (11.6, 3.6, 4.0, "7. cluster summary table", False),
        (3.6, 3.6, 3.5, "8. render PCA scatter + radar grid", True),
        (3.6, 1.2, 3.0, "9. cluster cards + interactive plots",
         False),
        (1.2, 3.6, 2.5, "10. select cluster → Download CSV", True),
        (3.6, 1.2, 2.0, "11. cluster membership CSV", False),
    ]
    for from_x, to_x, y, label, request in messages:
        linestyle = "-" if request else "--"
        _arrow(ax, (from_x, y), (to_x, y),
               style="->", lw=1.0, linestyle=linestyle)
        midx = (from_x + to_x) / 2
        ax.text(midx, y + 0.15, label, ha="center",
                fontsize=8.5, color=DARK)

    _save(fig, "figure_4_2_sequence_diagram.png")


# =========================== Figure 4.3: Activity =====================

def figure_4_3_activity_diagram() -> None:
    fig, ax = plt.subplots(figsize=(8, 13))
    ax.set_xlim(0, 8); ax.set_ylim(0, 15); ax.axis("off")
    ax.text(4, 14.5,
            "Figure 4.3 — Activity Diagram  (CohortIQ Pipeline)",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    ax.add_patch(plt.Circle((4, 13.8), 0.18, color=DARK))
    _arrow(ax, (4, 13.6), (4, 13.0))

    def action(y, label, color=LIGHT_BLUE):
        _box(ax, (2.2, y - 0.35), 3.6, 0.7, label,
             color=color, fontsize=10)
        return y

    def decision(y, label):
        diamond = mpatches.Polygon(
            [(4, y + 0.55), (4.9, y), (4, y - 0.55), (3.1, y)],
            linewidth=1.3, edgecolor=DARK, facecolor=WARM,
        )
        ax.add_patch(diamond)
        ax.text(4, y, label, ha="center", va="center",
                fontsize=9, fontweight="bold", color=DARK)

    decision(12.5, "Files\nalready\npresent?")
    ax.text(5.3, 12.5, "[yes]", fontsize=9, color=DARK)
    ax.text(2.7, 12.5, "[no]", fontsize=9, color=DARK)

    action(11.4, "Download OULAD ZIP")
    _arrow(ax, (4, 12.0), (4, 11.75))
    action(10.3, "Extract & flatten archive")
    _arrow(ax, (4, 11.05), (4, 10.65))
    action(9.2, "Clean: type coerce / null-fill / dedupe")
    _arrow(ax, (4, 9.95), (4, 9.55))
    action(8.1, "Write parquet via DuckDB")
    _arrow(ax, (4, 8.85), (4, 8.45))
    action(7.0, "Drop & recreate warehouse")
    _arrow(ax, (4, 7.75), (4, 7.35))
    action(5.9, "INSERT dims + facts; build views")
    _arrow(ax, (4, 6.65), (4, 6.25))
    action(4.8, "Build v_student_profiles view")
    _arrow(ax, (4, 5.55), (4, 5.15))
    action(3.7, "Sweep K = 2…10  →  pick best silhouette",
           color=PINK)
    _arrow(ax, (4, 4.45), (4, 4.05))
    action(2.6, "Fit KMeans(K) on full population + PCA(2)")
    _arrow(ax, (4, 3.35), (4, 2.95))
    action(1.5, "Persist cohort_segments.joblib", color=GREEN)
    _arrow(ax, (4, 2.20), (4, 1.85))

    ax.add_patch(plt.Circle((4, 0.7), 0.22, edgecolor=DARK,
                              facecolor="white", linewidth=1.3))
    ax.add_patch(plt.Circle((4, 0.7), 0.10, color=DARK))
    _arrow(ax, (4, 1.20), (4, 0.95))

    ax.plot([4.9, 6.5], [12.5, 12.5], color=DARK, lw=1.0)
    ax.plot([6.5, 6.5], [12.5, 9.55], color=DARK, lw=1.0)
    _arrow(ax, (6.5, 9.55), (5.8, 9.55))

    _save(fig, "figure_4_3_activity_diagram.png")


# =========================== Figure 4.4: ER Diagram ===================

def figure_4_4_er_diagram() -> None:
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14); ax.set_ylim(0, 9); ax.axis("off")
    ax.text(7, 8.6, "Figure 4.4 — Entity–Relationship Diagram",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    def entity(x, y, w, h, name, attrs, color=LIGHT_BLUE):
        ax.add_patch(mpatches.Rectangle((x, y), w, 0.5, linewidth=1.3,
                                          edgecolor=DARK,
                                          facecolor="#C4B5FD"))
        ax.text(x + w / 2, y + 0.25, name, ha="center", va="center",
                fontweight="bold", fontsize=10)
        ah = 0.28 * len(attrs)
        ax.add_patch(mpatches.Rectangle((x, y - ah), w, ah,
                                          linewidth=1.3,
                                          edgecolor=DARK,
                                          facecolor=color))
        for i, a in enumerate(attrs):
            prefix = ("PK " if "(PK)" in a
                      else "FK " if "(FK)" in a else "      ")
            display = a.replace(" (PK)", "").replace(" (FK)", "")
            ax.text(x + 0.1, y - 0.18 - i * 0.28, prefix + display,
                    fontsize=8.5, color=DARK, va="center",
                    fontfamily="monospace")

    entity(0.3, 7.5, 3.5, 1.2, "STUDENT",
           ["id_student (PK)", "gender", "region", "age_band",
            "highest_education", "imd_band", "disability"])
    entity(10.0, 7.5, 3.5, 1.2, "COURSE",
           ["code_module (PK)", "code_presentation (PK)",
            "module_presentation_length"])

    entity(0.3, 3.5, 3.5, 1.2, "ACTIVITY",
           ["id_site (PK)", "code_module (FK)",
            "code_presentation (FK)",
            "activity_type", "week_from", "week_to"])
    entity(10.0, 3.5, 3.5, 1.2, "ASSESSMENT",
           ["id_assessment (PK)", "code_module (FK)",
            "code_presentation (FK)",
            "assessment_type", "date", "weight"])

    entity(5.0, 5.5, 4.0, 1.4, "ENROLLMENT",
           ["id_student (FK)", "code_module (FK)",
            "code_presentation (FK)", "date_registration",
            "date_unregistration", "final_result"])

    entity(5.0, 1.5, 4.0, 1.4, "ENGAGEMENT_EVENT",
           ["id_student (FK)", "code_module (FK)",
            "code_presentation (FK)", "id_site (FK)",
            "date", "sum_click"])

    def rel(x1, y1, x2, y2, left_card, right_card):
        ax.plot([x1, x2], [y1, y2], color=DARK, lw=1.0)
        ax.text(x1 + 0.18 * (x2 - x1),
                y1 + 0.18 * (y2 - y1) + 0.15,
                left_card, fontsize=10, fontweight="bold",
                color=BLUE, ha="center",
                bbox=dict(boxstyle="round,pad=0.2",
                          facecolor="white", edgecolor="none"))
        ax.text(x1 + 0.82 * (x2 - x1),
                y1 + 0.82 * (y2 - y1) + 0.15,
                right_card, fontsize=10, fontweight="bold",
                color=BLUE, ha="center",
                bbox=dict(boxstyle="round,pad=0.2",
                          facecolor="white", edgecolor="none"))

    rel(3.8, 7.0, 5.0, 6.5, "1", "N")
    rel(9.0, 6.5, 10.0, 7.0, "N", "1")
    rel(3.8, 7.4, 5.0, 2.5, "1", "N")
    rel(10.0, 7.5, 3.8, 4.0, "1", "N")
    rel(11.5, 7.5, 11.5, 4.7, "1", "N")
    rel(3.8, 3.5, 5.0, 2.2, "1", "N")

    _save(fig, "figure_4_4_er_diagram.png")


# =========================== Figure 4.5: Star Schema ==================

def figure_4_5_star_schema() -> None:
    fig, ax = plt.subplots(figsize=(13, 9))
    ax.set_xlim(0, 13); ax.set_ylim(0, 9); ax.axis("off")
    ax.text(6.5, 8.6, "Figure 4.5 — Warehouse Star Schema",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    def table(x, y, w, h, name, cols, color=LIGHT_BLUE):
        ax.add_patch(mpatches.Rectangle((x, y), w, 0.5, linewidth=1.3,
                                          edgecolor=DARK,
                                          facecolor="#C4B5FD"))
        ax.text(x + w / 2, y + 0.25, name, ha="center", va="center",
                fontweight="bold", fontsize=10)
        ch = 0.27 * len(cols)
        ax.add_patch(mpatches.Rectangle((x, y - ch), w, ch,
                                          linewidth=1.3,
                                          edgecolor=DARK,
                                          facecolor=color))
        for i, c in enumerate(cols):
            ax.text(x + 0.1, y - 0.16 - i * 0.27, c, fontsize=8.5,
                    fontfamily="monospace", va="center")

    table(5.0, 6.7, 4.0, 0.9, "fact_engagement",
          ["id_student  FK", "code_module/pres  FK",
           "id_site  FK", "date", "sum_click"], color=GREEN)
    table(5.0, 4.3, 4.0, 0.9, "fact_assessment",
          ["id_student  FK", "id_assessment  FK",
           "code_module/pres  FK", "date_submitted",
           "score"], color=GREEN)
    table(5.0, 1.9, 4.0, 0.9, "fact_enrollment",
          ["id_student  FK", "code_module/pres  FK",
           "date_registration", "date_unregistration",
           "final_result", "is_withdrawn", "is_passed"], color=GREEN)

    table(0.5, 6.7, 3.5, 0.9, "dim_student",
          ["id_student  PK", "gender", "region", "age_band",
           "highest_education", "imd_band", "disability"])
    table(10.0, 6.7, 2.7, 0.9, "dim_activity",
          ["id_site  PK", "activity_type",
           "week_from", "week_to"])
    table(0.5, 1.9, 3.5, 0.9, "dim_course",
          ["code_module  PK", "code_presentation  PK",
           "module_presentation_length"])
    table(10.0, 1.9, 2.7, 0.9, "dim_assessment",
          ["id_assessment  PK", "assessment_type",
           "date", "weight"])

    def edge(x1, y1, x2, y2):
        ax.plot([x1, x2], [y1, y2], color=DARK, lw=1.0)

    edge(4.0, 6.4, 5.0, 6.5); edge(4.0, 6.4, 5.0, 4.1)
    edge(4.0, 6.4, 5.0, 1.7)
    edge(4.0, 1.7, 5.0, 1.7); edge(4.0, 1.7, 5.0, 4.1)
    edge(4.0, 1.7, 5.0, 6.5)
    edge(10.0, 6.4, 9.0, 6.5)
    edge(10.0, 1.7, 9.0, 4.1)

    _save(fig, "figure_4_5_star_schema.png")


# =========================== Wireframes 4.6 / 4.7 / 4.8 ===============

def _wireframe(title, sidebar_items, header, content_rows,
               out_name, fig_num):
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.set_xlim(0, 13); ax.set_ylim(0, 8); ax.axis("off")
    ax.text(6.5, 7.6, f"Figure {fig_num} — UI Wireframe: {title}",
            ha="center", fontsize=13, fontweight="bold", color=DARK)

    ax.add_patch(mpatches.Rectangle((0.5, 0.5), 12, 6.6,
                                      linewidth=1.5, edgecolor=DARK,
                                      facecolor="white"))
    ax.add_patch(mpatches.Rectangle((0.5, 6.5), 12, 0.6,
                                      linewidth=1.5, edgecolor=DARK,
                                      facecolor=GREY))
    for i, dot in enumerate(["#E25B47", "#E5A02C", "#5BC25C"]):
        ax.add_patch(plt.Circle((0.85 + i * 0.3, 6.8), 0.1, color=dot))
    ax.text(2.0, 6.8, "cohortiq.streamlit.app  /  " + title,
            fontsize=10, va="center", color=DARK)

    ax.add_patch(mpatches.Rectangle((0.7, 0.7), 2.3, 5.7,
                                      linewidth=1.0, edgecolor=DARK,
                                      facecolor=LIGHT_BLUE))
    ax.text(1.85, 6.15, "CohortIQ 🧬", ha="center",
            fontsize=11, fontweight="bold", color=DARK)
    for i, item in enumerate(sidebar_items):
        bold = "←" in item
        ax.text(0.85, 5.5 - i * 0.4, item, fontsize=9.5,
                fontweight="bold" if bold else "normal", color=DARK)

    ax.add_patch(FancyBboxPatch(
        (3.2, 5.55), 9.1, 0.85,
        boxstyle="round,pad=0.05,rounding_size=0.20",
        linewidth=1.0, edgecolor=DARK, facecolor=BLUE,
    ))
    ax.text(3.4, 6.10, header, fontsize=11, fontweight="bold",
            color="white", va="center")
    ax.text(3.4, 5.78, "Gradient hero banner with eyebrow + emoji",
            fontsize=8, color="white", va="center", style="italic")

    for row in content_rows:
        ax.add_patch(mpatches.Rectangle(
            (row["x"], row["y"]), row["w"], row["h"],
            linewidth=1.0, edgecolor=DARK,
            facecolor=row.get("color", GREY)))
        ax.text(row["x"] + row["w"] / 2,
                row["y"] + row["h"] / 2,
                row["label"], ha="center", va="center",
                fontsize=row.get("fs", 9), color=DARK)

    _save(fig, out_name)


def figure_4_6_wf_home() -> None:
    _wireframe(
        title="Home / Overview",
        sidebar_items=["Home  ←", "Cohort Overview",
                       "Cluster Profiles", "Course Comparison",
                       "Cluster Explorer", "Recommendations"],
        header="🧬 CohortIQ — Learner Segmentation Platform",
        content_rows=[
            {"x": 3.3, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Learners\n28.8K"},
            {"x": 5.1, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Presentations\n22"},
            {"x": 6.9, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Enrollments\n32.6K"},
            {"x": 8.7, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "VLE Clicks\n39.6M"},
            {"x": 10.5, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Submissions\n173.7K"},
            {"x": 3.3, "y": 2.5, "w": 8.9, "h": 1.7,
             "label": "Tabbed: Dashboard pages • Analytical "
                      "approach • Pipeline",
             "color": LIGHT_BLUE},
            {"x": 3.3, "y": 0.9, "w": 8.9, "h": 1.4,
             "label": "Pipeline diagram (ASCII art)",
             "color": GREEN},
        ],
        out_name="figure_4_6_wf_home.png",
        fig_num="4.6",
    )


def figure_4_7_wf_overview() -> None:
    _wireframe(
        title="Cohort Overview Page",
        sidebar_items=["Home", "Cohort Overview  ←",
                       "Cluster Profiles", "Course Comparison",
                       "Cluster Explorer", "Recommendations"],
        header="📊 Cohort Overview",
        content_rows=[
            {"x": 3.3, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "K (clusters)\n3"},
            {"x": 5.1, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Silhouette\n0.43"},
            {"x": 6.9, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Segmented\n32.6K"},
            {"x": 8.7, "y": 4.4, "w": 1.7, "h": 0.9,
             "label": "Largest cluster\n66.1%"},
            {"x": 3.3, "y": 2.5, "w": 8.9, "h": 1.7,
             "label": "Tabs: Sizes • Outcomes • Demographics  "
                      "(bar / grouped bar / heatmap inside each)",
             "color": LIGHT_BLUE},
            {"x": 3.3, "y": 0.9, "w": 8.9, "h": 1.4,
             "label": "Active tab chart panel",
             "color": GREEN},
        ],
        out_name="figure_4_7_wf_overview.png",
        fig_num="4.7",
    )


def figure_4_8_wf_clusters() -> None:
    _wireframe(
        title="Cluster Profiles Page",
        sidebar_items=["Home", "Cohort Overview",
                       "Cluster Profiles  ←", "Course Comparison",
                       "Cluster Explorer", "Recommendations"],
        header="🧬 Cluster Profiles",
        content_rows=[
            {"x": 3.3, "y": 4.7, "w": 4.3, "h": 1.7,
             "label": "Cluster 00 — Consistent\n(coloured-border card)",
             "color": PINK},
            {"x": 7.9, "y": 4.7, "w": 4.3, "h": 1.7,
             "label": "Cluster 01 — Disengaged\n(coloured-border card)",
             "color": WARM},
            {"x": 3.3, "y": 2.6, "w": 4.3, "h": 1.9,
             "label": "Cluster 02 — Exploratory radar",
             "color": LIGHT_BLUE},
            {"x": 7.9, "y": 2.6, "w": 4.3, "h": 1.9,
             "label": "Cluster 00 — Consistent radar",
             "color": LIGHT_BLUE},
            {"x": 3.3, "y": 0.9, "w": 8.9, "h": 1.4,
             "label": "Expander: full centroid table",
             "color": GREEN},
        ],
        out_name="figure_4_8_wf_clusters.png",
        fig_num="4.8",
    )


# =========================== Figures 6.1 / 6.2 ========================

def _load_segmentation():
    import joblib
    return joblib.load(ROOT / "models" / "cohort_segments.joblib")


def figure_6_1_silhouette_by_k() -> None:
    art = _load_segmentation()
    scores = art["silhouette_per_k"]
    best_k = art["k"]
    ks = sorted(scores)
    vals = [scores[k] for k in ks]

    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.plot(ks, vals, color=BLUE, lw=2.0, marker="o", markersize=9,
            markerfacecolor="white", markeredgecolor=BLUE,
            markeredgewidth=2.0)
    ax.axvline(best_k, color="#EC4899", linestyle="--", lw=1.5,
               label=f"selected K = {best_k}")
    for k, v in zip(ks, vals):
        ax.text(k, v + 0.005, f"{v:.3f}", ha="center", fontsize=9,
                color=DARK)
    ax.set_xticks(ks)
    ax.set_xlabel("Number of clusters (K)", fontsize=11)
    ax.set_ylabel("Silhouette score (best of 3 fits)", fontsize=11)
    ax.set_title(
        "Figure 6.1 — Silhouette score sweep across K = 2 … 10",
        fontsize=13, fontweight="bold", color=DARK, pad=14,
    )
    ax.grid(alpha=0.3)
    ax.legend(loc="lower right", fontsize=10)
    _save(fig, "figure_6_1_silhouette_by_k.png")


def figure_6_2_cluster_outcome_heatmap() -> None:
    art = _load_segmentation()
    mix = art["outcome_mix"].copy()
    # Plotly index-on-cluster: convert to matrix
    fig, ax = plt.subplots(figsize=(9, 5))
    labels_y = [f"Cluster {c}" for c in mix.index]
    labels_x = mix.columns.tolist()
    data = (mix.values * 100)
    im = ax.imshow(data, cmap="Purples", aspect="auto", vmin=0, vmax=100)
    ax.set_xticks(range(len(labels_x))); ax.set_yticks(range(len(labels_y)))
    ax.set_xticklabels(labels_x, fontsize=11)
    ax.set_yticklabels(labels_y, fontsize=11)
    for i in range(len(labels_y)):
        for j in range(len(labels_x)):
            txt_color = "white" if data[i, j] > 50 else DARK
            ax.text(j, i, f"{data[i, j]:.1f}%", ha="center",
                    va="center", fontsize=12, fontweight="bold",
                    color=txt_color)
    ax.set_title(
        "Figure 6.2 — Outcome share (%) within each cluster",
        fontsize=13, fontweight="bold", color=DARK, pad=14,
    )
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="% share")
    _save(fig, "figure_6_2_outcome_heatmap.png")


# =========================== Figure 7.1: Query Latency ================

def figure_7_1_query_latency() -> None:
    import time
    import duckdb

    db = ROOT / "data" / "warehouse.duckdb"
    con = duckdb.connect(str(db), read_only=True)

    queries = {
        "v_cohort_summary\n(per-course KPIs)":
            "SELECT * FROM v_cohort_summary",
        "Outcome distribution\n(fact_enrollment)":
            "SELECT final_result, COUNT(*) FROM fact_enrollment "
            "GROUP BY final_result",
        "Cluster profile features\n(v_student_profiles)":
            "SELECT * FROM v_student_profiles "
            "WHERE code_module='AAA' AND code_presentation='2014J'",
        "Activity-type clicks\n(JOIN fact × dim)":
            "SELECT a.activity_type, SUM(fe.sum_click) "
            "FROM fact_engagement fe JOIN dim_activity a USING (id_site) "
            "GROUP BY a.activity_type",
        "Engagement timeline\n(fact_engagement, 300 days)":
            "SELECT date, SUM(sum_click) FROM fact_engagement "
            "WHERE date BETWEEN -30 AND 270 "
            "GROUP BY date ORDER BY date",
    }

    timings = {}
    for label, sql in queries.items():
        con.execute(sql).fetchall()
        samples = []
        for _ in range(3):
            t0 = time.perf_counter()
            con.execute(sql).fetchall()
            samples.append((time.perf_counter() - t0) * 1000)
        timings[label] = min(samples)
    con.close()

    labels = list(timings.keys())
    values = [timings[k] for k in labels]
    fig, ax = plt.subplots(figsize=(12, 5.5))
    bars = ax.barh(labels, values, color=BLUE,
                   edgecolor=DARK, linewidth=0.8)
    ax.set_xlabel("Query latency  (milliseconds, best of 3 runs)",
                  fontsize=11)
    ax.set_title(
        "Figure 7.1 — DuckDB query latency for principal "
        "dashboard queries",
        fontsize=13, fontweight="bold", color=DARK, pad=14,
    )
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.3)
    for b, v in zip(bars, values):
        ax.text(v + max(values) * 0.01,
                b.get_y() + b.get_height() / 2,
                f"{v:.1f} ms", va="center", fontsize=10, color=DARK)
    _save(fig, "figure_7_1_query_latency.png")


# =========================== run ======================================

if __name__ == "__main__":
    figure_3_1_architecture()
    figure_3_2_dfd_level_0()
    figure_3_3_dfd_level_1()
    figure_3_4_use_case()
    print("Chapter-3 figures generated.")
    figure_4_1_class_diagram()
    figure_4_2_sequence_diagram()
    figure_4_3_activity_diagram()
    figure_4_4_er_diagram()
    figure_4_5_star_schema()
    figure_4_6_wf_home()
    figure_4_7_wf_overview()
    figure_4_8_wf_clusters()
    print("Chapter-4 figures generated.")
    figure_6_1_silhouette_by_k()
    figure_6_2_cluster_outcome_heatmap()
    print("Chapter-6 figures generated.")
    figure_7_1_query_latency()
    print("Chapter-7 figures generated.")
