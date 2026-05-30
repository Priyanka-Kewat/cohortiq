"""Plotly chart helpers — CohortIQ palette and base template."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

# Distinct-colour palette matching the cluster-card border colours
PALETTE = [
    "#7C3AED", "#EC4899", "#F59E0B", "#10B981", "#3B82F6",
    "#EF4444", "#14B8A6", "#A855F7", "#F97316", "#06B6D4",
]


def _register_template() -> str:
    """Register a CohortIQ Plotly template once at import time."""
    name = "cohortiq"
    if name in pio.templates:
        return name
    pio.templates[name] = go.layout.Template(
        layout=dict(
            paper_bgcolor="white",
            plot_bgcolor="#FAFAFA",
            font=dict(
                family='-apple-system, BlinkMacSystemFont, "Segoe UI", '
                       'Roboto, sans-serif',
                color="#1F1B3A",
                size=12,
            ),
            title=dict(
                font=dict(size=15, color="#4C1D95"),
                x=0.02, xanchor="left", pad=dict(t=8),
            ),
            xaxis=dict(
                gridcolor="#EDE9FE",
                zerolinecolor="#DDD6FE",
                linecolor="#C4B5FD",
            ),
            yaxis=dict(
                gridcolor="#EDE9FE",
                zerolinecolor="#DDD6FE",
                linecolor="#C4B5FD",
            ),
            legend=dict(
                orientation="h", yanchor="bottom", y=-0.25,
                bgcolor="rgba(0,0,0,0)",
            ),
            colorway=PALETTE,
        )
    )
    return name


TEMPLATE = _register_template()


def _common(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        margin=dict(l=12, r=12, t=52, b=12),
        legend_title_text="",
    )
    return fig


def scatter(df: pd.DataFrame, x: str, y: str, color: str | None = None,
            title: str = "", hover_data=None, size=None) -> go.Figure:
    fig = px.scatter(df, x=x, y=y, color=color, size=size,
                     hover_data=hover_data, template=TEMPLATE, title=title,
                     color_discrete_sequence=PALETTE, opacity=0.7)
    return _common(fig)


def bar(df: pd.DataFrame, x: str, y: str, color: str | None = None,
        title: str = "", orientation: str = "v") -> go.Figure:
    fig = px.bar(df, x=x, y=y, color=color, orientation=orientation,
                 template=TEMPLATE, title=title,
                 color_discrete_sequence=PALETTE)
    return _common(fig)


def grouped_bar(df: pd.DataFrame, x: str, y: str, color: str,
                title: str = "") -> go.Figure:
    fig = px.bar(df, x=x, y=y, color=color, barmode="group",
                 template=TEMPLATE, title=title,
                 color_discrete_sequence=PALETTE)
    return _common(fig)


def line(df: pd.DataFrame, x: str, y: str, color: str | None = None,
         title: str = "") -> go.Figure:
    fig = px.line(df, x=x, y=y, color=color, template=TEMPLATE,
                  title=title, color_discrete_sequence=PALETTE)
    return _common(fig)


def heatmap(df: pd.DataFrame, x: str, y: str, z: str, title: str = "") -> go.Figure:
    pivot = df.pivot(index=y, columns=x, values=z)
    fig = px.imshow(pivot, template=TEMPLATE, title=title,
                    color_continuous_scale="Purples",
                    aspect="auto", text_auto=".0f")
    return _common(fig)


def radar(values: list[float], categories: list[str],
          name: str, title: str = "") -> go.Figure:
    """Cluster-profile radar chart (one trace per cluster)."""
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values + values[:1],
        theta=categories + categories[:1],
        fill="toself", name=name,
    ))
    fig.update_layout(
        title=title, template=TEMPLATE,
        polar=dict(radialaxis=dict(visible=True)),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig
