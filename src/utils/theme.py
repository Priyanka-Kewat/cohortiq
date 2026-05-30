"""CohortIQ visual theme — custom CSS + reusable layout components.

The intent is to give CohortIQ a distinctive look from a plain Streamlit
default: a gradient hero band at the top of every page, soft purple
metric cards, pill-shaped cluster badges, monospace numerals, and a
custom sidebar accent.

Call `theme.inject()` once per page after `st.set_page_config` and then
use `theme.hero(...)`, `theme.section_header(...)`, `theme.cluster_card(...)`
where you would otherwise use `st.title` / `st.subheader`.
"""

from __future__ import annotations

import streamlit as st

# Cluster palette — distinct 10-colour series matching the gradient hero
CLUSTER_COLOURS = [
    "#7C3AED",  # violet 600
    "#EC4899",  # pink 500
    "#F59E0B",  # amber 500
    "#10B981",  # emerald 500
    "#3B82F6",  # blue 500
    "#EF4444",  # red 500
    "#14B8A6",  # teal 500
    "#A855F7",  # purple 500
    "#F97316",  # orange 500
    "#06B6D4",  # cyan 500
]


CSS = """
<style>
/* ---------- Global font tweaks ---------- */
html, body, [class*="css"]  {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

/* ---------- Hero banner ---------- */
.cohortiq-hero {
    background: linear-gradient(135deg, #4C1D95 0%, #7C3AED 55%, #A78BFA 100%);
    padding: 30px 36px;
    border-radius: 18px;
    color: white;
    margin: 0 0 26px 0;
    box-shadow: 0 12px 30px -12px rgba(76, 29, 149, 0.45);
    position: relative;
    overflow: hidden;
}
.cohortiq-hero::after {
    content: "";
    position: absolute;
    right: -60px; top: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(255,255,255,0.18) 0%, transparent 70%);
    border-radius: 50%;
}
.cohortiq-hero .eyebrow {
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 600;
    color: rgba(255,255,255,0.75);
    margin: 0 0 6px 0;
}
.cohortiq-hero h1 {
    color: white !important;
    margin: 0 !important;
    font-size: 34px !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    letter-spacing: -0.5px;
}
.cohortiq-hero p.subtitle {
    color: rgba(255,255,255,0.90) !important;
    margin: 10px 0 0 0 !important;
    font-size: 15px !important;
    line-height: 1.55 !important;
    max-width: 720px;
}

/* ---------- Section header ---------- */
.cohortiq-section {
    display: flex;
    align-items: center;
    margin: 28px 0 14px 0;
    gap: 12px;
}
.cohortiq-section .badge {
    background: #EDE9FE;
    color: #6D28D9;
    padding: 2px 10px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.cohortiq-section .label {
    font-size: 20px;
    font-weight: 700;
    color: #1F1B3A;
    letter-spacing: -0.3px;
}

/* ---------- Metric cards ---------- */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #FAF7FF 0%, #F4F0FF 100%);
    border: 1px solid #DDD6FE;
    border-radius: 14px;
    padding: 16px 18px;
    box-shadow: 0 1px 4px rgba(76, 29, 149, 0.05);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 16px -8px rgba(76, 29, 149, 0.25);
}
[data-testid="stMetricValue"] {
    font-family: "SF Mono", Monaco, Menlo, "Courier New", monospace !important;
    font-weight: 700 !important;
    color: #1F1B3A !important;
    font-size: 22px !important;     /* shrunk so 7-digit numbers don't truncate */
}
[data-testid="stMetricLabel"] {
    color: #6D28D9 !important;
    text-transform: uppercase;
    font-size: 10px !important;
    font-weight: 600 !important;
    letter-spacing: 0.6px !important;
}
[data-testid="stMetricDelta"] {
    color: #6D28D9 !important;
    font-size: 12px !important;
}

/* ---------- Cluster card ---------- */
.cluster-card {
    background: white;
    border-left: 4px solid var(--cluster-color, #7C3AED);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    border-top: 1px solid #F3F4F6;
    border-right: 1px solid #F3F4F6;
    border-bottom: 1px solid #F3F4F6;
}
.cluster-card .pill {
    display: inline-block;
    background: var(--cluster-color, #7C3AED);
    color: white;
    padding: 2px 12px;
    border-radius: 999px;
    font-family: "SF Mono", Monaco, monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
}
.cluster-card h3 {
    margin: 0 0 4px 0 !important;
    color: #1F1B3A !important;
    font-size: 18px !important;
    font-weight: 700 !important;
}
.cluster-card .stats {
    color: #6B7280;
    font-size: 13px;
    margin: 6px 0;
    font-family: "SF Mono", Monaco, monospace;
}
.cluster-card .action {
    background: #FAF7FF;
    border-radius: 8px;
    padding: 10px 12px;
    margin-top: 10px;
    font-size: 13px;
    color: #4B5563;
    border-left: 3px solid #C4B5FD;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FAF7FF 0%, #F4F0FF 100%);
    border-right: 1px solid #E9E4F7;
}
[data-testid="stSidebar"] h1 {
    color: #4C1D95 !important;
    font-size: 22px !important;
}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    border-bottom: 2px solid #EDE9FE;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    padding: 10px 18px;
    border-radius: 8px 8px 0 0;
    color: #6B7280;
    font-weight: 500;
    font-size: 14px;
}
.stTabs [aria-selected="true"] {
    background: #EDE9FE !important;
    color: #6D28D9 !important;
    font-weight: 700 !important;
}

/* ---------- DataFrame ---------- */
[data-testid="stDataFrame"] {
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #E9E4F7;
}

/* ---------- Plotly container ---------- */
.js-plotly-plot {
    border-radius: 12px;
    background: white;
}

/* ---------- Footer note ---------- */
.cohortiq-footer {
    margin-top: 40px;
    padding-top: 16px;
    border-top: 1px solid #E5E7EB;
    color: #9CA3AF;
    font-size: 12px;
    text-align: center;
    font-family: "SF Mono", Monaco, monospace;
}

/* Hide default Streamlit "Made with Streamlit" footer */
footer {visibility: hidden;}

/* Reduce padding at top of app */
.block-container {
    padding-top: 1.5rem !important;
}
</style>
"""


# --------------------------------------------------------------- components

def inject() -> None:
    """Inject the global CSS. Call once at the top of every page."""
    st.markdown(CSS, unsafe_allow_html=True)


def hero(eyebrow: str, title: str, subtitle: str, emoji: str = "🧬") -> None:
    """Gradient hero band that replaces st.title on every page."""
    st.markdown(
        f"""
        <div class="cohortiq-hero">
            <p class="eyebrow">{eyebrow}</p>
            <h1>{emoji} {title}</h1>
            <p class="subtitle">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section(label: str, badge: str = "") -> None:
    """Render a coloured section header — sits above a chart or table."""
    badge_html = f'<span class="badge">{badge}</span>' if badge else ""
    st.markdown(
        f'<div class="cohortiq-section">'
        f'{badge_html}<span class="label">{label}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def cluster_card(
    cluster_id: int,
    archetype: str,
    size: int,
    share_pct: float,
    pass_rate: float,
    withdraw_rate: float,
    action: str,
) -> None:
    """Render a single cluster card with a coloured left border + action box."""
    colour = CLUSTER_COLOURS[cluster_id % len(CLUSTER_COLOURS)]
    st.markdown(
        f"""
        <div class="cluster-card" style="--cluster-color: {colour}">
            <span class="pill">CLUSTER {cluster_id:02d}</span>
            <h3>{archetype}</h3>
            <div class="stats">
                Size: <strong>{size:,}</strong> learners
                &nbsp;·&nbsp; {share_pct:.1f}% of cohort
                &nbsp;·&nbsp; Pass {pass_rate:.0f}%
                &nbsp;·&nbsp; Withdraw {withdraw_rate:.0f}%
            </div>
            <div class="action"><strong>Recommended action.</strong> {action}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def footer() -> None:
    """Slim brand footer that anchors the page."""
    st.markdown(
        '<div class="cohortiq-footer">CohortIQ · '
        'Streamlit · DuckDB · scikit-learn · Open source under MIT'
        '</div>',
        unsafe_allow_html=True,
    )
