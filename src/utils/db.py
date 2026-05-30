"""Cached DuckDB access for the CohortIQ dashboard."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "warehouse.duckdb"


def warehouse_ready() -> bool:
    return DB_PATH.exists()


@st.cache_resource(show_spinner=False)
def conn() -> duckdb.DuckDBPyConnection:
    if not warehouse_ready():
        raise FileNotFoundError(
            f"Warehouse not found at {DB_PATH}. "
            "Run `python -m src.etl.run_pipeline` first."
        )
    return duckdb.connect(str(DB_PATH), read_only=True)


@st.cache_data(ttl=3600, show_spinner=False)
def sql(query: str, params: tuple | None = None) -> pd.DataFrame:
    c = conn()
    if params:
        return c.execute(query, params).df()
    return c.execute(query).df()


@st.cache_data(ttl=3600, show_spinner=False)
def list_courses() -> pd.DataFrame:
    return sql(
        """
        SELECT code_module, code_presentation, module_presentation_length
        FROM dim_course
        ORDER BY code_module, code_presentation
        """
    )


@st.cache_data(ttl=3600, show_spinner=False)
def warehouse_stats() -> dict:
    c = conn()
    row = c.execute(
        """
        SELECT
            (SELECT COUNT(DISTINCT id_student) FROM dim_student)  AS learners,
            (SELECT COUNT(*) FROM dim_course)                      AS presentations,
            (SELECT COUNT(*) FROM fact_enrollment)                 AS enrollments,
            (SELECT SUM(sum_click)::BIGINT FROM fact_engagement)   AS clicks,
            (SELECT COUNT(*) FROM fact_assessment)                 AS submissions
        """
    ).fetchone()
    return {
        "learners":       row[0],
        "presentations":  row[1],
        "enrollments":    row[2],
        "clicks":         row[3],
        "submissions":    row[4],
    }
