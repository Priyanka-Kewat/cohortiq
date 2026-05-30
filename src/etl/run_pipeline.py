"""Full pipeline: fetch → clean → warehouse build → cohort segmentation.

Usage:
    python -m src.etl.run_pipeline
"""

from __future__ import annotations

import sys

from src.etl import build_warehouse, clean, download_data
from src.ml import segment_cohort


def main() -> int:
    print("=" * 72)
    print("STEP 1/4   Download raw OULAD CSVs")
    print("=" * 72)
    download_data.main()

    print("\n" + "=" * 72)
    print("STEP 2/4   Clean & serialise to parquet")
    print("=" * 72)
    clean.main()

    print("\n" + "=" * 72)
    print("STEP 3/4   Build DuckDB warehouse + analytical views")
    print("=" * 72)
    build_warehouse.main()

    print("\n" + "=" * 72)
    print("STEP 4/4   Segment cohort (KMeans on v_student_profiles)")
    print("=" * 72)
    segment_cohort.main()

    print("\nall stages complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
