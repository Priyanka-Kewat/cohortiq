"""Clean OULAD CSVs and serialise them as columnar parquet.

The cleaning step is OULAD-specific:

  * the literal character "?" is the OULAD missing-value marker and is
    converted to a true null at read time;
  * all column names are coerced to lowercase snake_case for downstream
    SQL ergonomics;
  * data types are pinned so DuckDB's columnar engine can apply efficient
    compression and predicate push-down later.

Parquet is written through DuckDB's native engine (the `COPY ... FORMAT
PARQUET` SQL form) so we do not require pyarrow — this matters when
deploying to Streamlit Community Cloud, whose build image does not ship
a matching pyarrow wheel for every Python version it supports.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"


# ----------------------------------------------------------------- helpers


def _read(name: str) -> pd.DataFrame:
    frame = pd.read_csv(RAW / name, na_values=["?"])
    frame.columns = [col.strip().lower() for col in frame.columns]
    return frame


def _dump_parquet(frame: pd.DataFrame, target: Path) -> None:
    con = duckdb.connect(":memory:")
    con.register("staging", frame)
    con.execute(
        f"COPY (SELECT * FROM staging) TO '{target.as_posix()}' (FORMAT PARQUET)"
    )
    con.close()


# ----------------------------------------------------------------- per-table


def courses() -> pd.DataFrame:
    df = _read("courses.csv")
    df["module_presentation_length"] = df["module_presentation_length"].astype("int32")
    return df


def students() -> pd.DataFrame:
    df = _read("studentInfo.csv")
    df["num_of_prev_attempts"] = df["num_of_prev_attempts"].fillna(0).astype("int16")
    df["studied_credits"] = df["studied_credits"].astype("int16")
    df["imd_band"] = df["imd_band"].fillna("Unknown").str.replace("-", "–").str.strip()
    for col in ("gender", "region", "highest_education",
                "age_band", "disability", "final_result"):
        df[col] = df[col].astype("category")
    df = df.drop_duplicates(subset=["id_student", "code_module", "code_presentation"])
    return df


def registrations() -> pd.DataFrame:
    df = _read("studentRegistration.csv")
    df["date_registration"] = pd.to_numeric(df["date_registration"], errors="coerce")
    df["date_unregistration"] = pd.to_numeric(df["date_unregistration"], errors="coerce")
    return df


def assessments() -> pd.DataFrame:
    df = _read("assessments.csv")
    df["weight"] = df["weight"].astype("float32")
    df["date"] = pd.to_numeric(df["date"], errors="coerce")
    df["assessment_type"] = df["assessment_type"].astype("category")
    return df


def student_assessment() -> pd.DataFrame:
    df = _read("studentAssessment.csv")
    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["is_banked"] = df["is_banked"].astype("int8")
    df = df.dropna(subset=["score"])
    df = df[df["score"].between(0, 100)]
    return df


def vle_activity() -> pd.DataFrame:
    df = _read("vle.csv")
    df["activity_type"] = df["activity_type"].astype("category")
    df["week_from"] = pd.to_numeric(df["week_from"], errors="coerce").astype("Int32")
    df["week_to"] = pd.to_numeric(df["week_to"], errors="coerce").astype("Int32")
    return df


def student_vle() -> pd.DataFrame:
    df = _read("studentVle.csv")
    df["sum_click"] = df["sum_click"].astype("int32")
    df["date"] = df["date"].astype("int32")
    df = df[df["sum_click"] > 0]
    return df


PIPELINE = {
    "courses":              courses,
    "students":             students,
    "registrations":        registrations,
    "assessments":          assessments,
    "student_assessment":   student_assessment,
    "vle_activity":         vle_activity,
    "student_vle":          student_vle,
}


def main() -> int:
    PROC.mkdir(parents=True, exist_ok=True)
    for name, fn in PIPELINE.items():
        print(f"cleaning {name} …", flush=True)
        df = fn()
        target = PROC / f"{name}.parquet"
        _dump_parquet(df, target)
        print(f"  → {target.name}  rows={len(df):,}  cols={df.shape[1]}")
    print(f"done. parquet written to {PROC}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
