"""Materialise the CohortIQ DuckDB warehouse from the cleaned parquet files.

The script is idempotent: it deletes any prior warehouse file before
re-creating the schema, which keeps the resulting artefact bit-stable
given identical input data.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
DB = ROOT / "data" / "warehouse.duckdb"
SCHEMA_SQL = ROOT / "src" / "warehouse" / "schema.sql"


def _drop_existing(path: Path) -> None:
    if path.exists():
        path.unlink()
    wal = path.with_suffix(path.suffix + ".wal")
    if wal.exists():
        wal.unlink()


def main() -> int:
    if not PROC.exists():
        raise SystemExit("data/processed/ missing — run src/etl/clean.py first.")

    _drop_existing(DB)
    con = duckdb.connect(str(DB))
    print(f"opened {DB.name}")

    print(f"applying {SCHEMA_SQL.name}")
    con.execute(SCHEMA_SQL.read_text())

    def loader(table: str, parquet: str, columns: list[str], select_from: str | None = None):
        col_list = ", ".join(columns)
        source = select_from or f"read_parquet('{(PROC / parquet).as_posix()}')"
        con.execute(f"INSERT INTO {table} ({col_list}) SELECT {col_list} FROM {source}")

    print("loading dim_course")
    loader("dim_course", "courses.parquet",
           ["code_module", "code_presentation", "module_presentation_length"])

    print("loading dim_student")
    loader("dim_student", "students.parquet",
           ["id_student", "code_module", "code_presentation",
            "gender", "region", "highest_education",
            "imd_band", "age_band", "disability",
            "num_of_prev_attempts", "studied_credits"])

    print("loading dim_activity")
    loader("dim_activity", "vle_activity.parquet",
           ["id_site", "code_module", "code_presentation",
            "activity_type", "week_from", "week_to"])

    print("loading dim_assessment")
    loader("dim_assessment", "assessments.parquet",
           ["id_assessment", "code_module", "code_presentation",
            "assessment_type", "date", "weight"])

    print("loading fact_engagement")
    loader("fact_engagement", "student_vle.parquet",
           ["id_student", "code_module", "code_presentation",
            "id_site", "date", "sum_click"])

    print("loading fact_assessment")
    con.execute(f"""
        INSERT INTO fact_assessment (
            id_student, id_assessment, code_module, code_presentation,
            date_submitted, is_banked, score
        )
        SELECT sa.id_student, sa.id_assessment,
               a.code_module, a.code_presentation,
               sa.date_submitted, sa.is_banked, sa.score
        FROM read_parquet('{(PROC / "student_assessment.parquet").as_posix()}') sa
        JOIN read_parquet('{(PROC / "assessments.parquet").as_posix()}') a
          USING (id_assessment)
    """)

    print("loading fact_enrollment")
    con.execute(f"""
        INSERT INTO fact_enrollment (
            id_student, code_module, code_presentation,
            date_registration, date_unregistration,
            final_result, is_withdrawn, is_passed
        )
        SELECT
            s.id_student,
            s.code_module,
            s.code_presentation,
            r.date_registration,
            r.date_unregistration,
            s.final_result,
            s.final_result = 'Withdrawn' AS is_withdrawn,
            s.final_result IN ('Pass', 'Distinction') AS is_passed
        FROM read_parquet('{(PROC / "students.parquet").as_posix()}') s
        LEFT JOIN read_parquet('{(PROC / "registrations.parquet").as_posix()}') r
            USING (id_student, code_module, code_presentation)
    """)

    print("\nrow counts:")
    for table in ("dim_course", "dim_student", "dim_activity", "dim_assessment",
                  "fact_enrollment", "fact_assessment", "fact_engagement"):
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"  {table:<20s} {n:>12,}")

    con.execute("CHECKPOINT")
    con.close()
    print(f"\nwarehouse ready → {DB}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
