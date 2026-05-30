"""Fetch the Open University Learning Analytics Dataset (OULAD).

CohortIQ uses the OULAD release as its empirical base. The dataset is
anonymised and released under CC-BY-4.0. We try a primary mirror first
(UCI ML Repository) and fall back to the Open University KMI portal if
the primary host is unreachable.
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

import requests

# Two known-good hosts. The list is tried in order; the first 2xx wins.
MIRRORS = (
    "https://archive.ics.uci.edu/static/public/349/"
    "open+university+learning+analytics+dataset.zip",
    "https://analyse.kmi.open.ac.uk/open-dataset/download",
)

# Files we expect once the archive has been unpacked.
EXPECTED = frozenset({
    "studentInfo.csv",
    "studentRegistration.csv",
    "studentAssessment.csv",
    "studentVle.csv",
    "vle.csv",
    "assessments.csv",
    "courses.csv",
})

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
ARCHIVE = RAW / "oulad.zip"


def _have_all_csvs() -> bool:
    return all((RAW / name).exists() for name in EXPECTED)


def _stream_to_disk(url: str, dest: Path) -> bool:
    print(f"  fetching  {url}")
    try:
        with requests.get(
            url,
            stream=True,
            timeout=180,
            headers={"User-Agent": "cohortiq/0.1"},
        ) as response:
            response.raise_for_status()
            total = int(response.headers.get("content-length", 0))
            received = 0
            with dest.open("wb") as fh:
                for chunk in response.iter_content(chunk_size=2 ** 16):
                    if chunk:
                        fh.write(chunk)
                        received += len(chunk)
                        if total:
                            pct = received * 100 / total
                            print(
                                f"    {received/1e6:6.1f} / {total/1e6:6.1f} MB "
                                f"({pct:5.1f}%)",
                                end="\r",
                            )
            print()
        return True
    except requests.HTTPError as err:
        print(f"    {err}")
        return False
    except requests.RequestException as err:
        print(f"    network error: {err}")
        return False


def _flatten_extracted_csvs() -> None:
    """Mirrors sometimes wrap the CSVs in a sub-folder. Bring them up to RAW."""
    for name in EXPECTED:
        if (RAW / name).exists():
            continue
        nested = next(RAW.rglob(name), None)
        if nested is not None:
            print(f"  flattening {nested.relative_to(RAW)} → {name}")
            shutil.move(str(nested), str(RAW / name))

    # Drop any subdirectory that emptied out as a result of the flatten.
    for child in [c for c in RAW.iterdir() if c.is_dir()]:
        try:
            child.rmdir()
        except OSError:
            pass


def fetch() -> None:
    RAW.mkdir(parents=True, exist_ok=True)

    for mirror in MIRRORS:
        if _stream_to_disk(mirror, ARCHIVE):
            print(f"  saved → {ARCHIVE}")
            break
    else:
        raise RuntimeError(
            "Every OULAD mirror returned an error. Place the seven CSVs "
            f"manually into {RAW}/ if your network blocks both hosts."
        )

    print(f"  extracting  {ARCHIVE.name}")
    with zipfile.ZipFile(ARCHIVE) as archive:
        archive.extractall(RAW)
    _flatten_extracted_csvs()

    missing = sorted(EXPECTED - {p.name for p in RAW.iterdir()})
    if missing:
        raise RuntimeError(f"Archive did not contain: {missing}")

    print("  expected files present:")
    for name in sorted(EXPECTED):
        size_mb = (RAW / name).stat().st_size / 1e6
        print(f"    {name:<30s} {size_mb:>7.2f} MB")


def main() -> int:
    if _have_all_csvs():
        print("OULAD already on disk — skipping fetch.")
        return 0
    fetch()
    return 0


if __name__ == "__main__":
    sys.exit(main())
