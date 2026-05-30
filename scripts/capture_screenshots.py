"""Capture full-page screenshots of every CohortIQ page via headless Chromium."""

from __future__ import annotations

import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

BASE = "http://localhost:8501"
PAGES = [
    ("cohortiq_1_home.png",                f"{BASE}/"),
    ("cohortiq_2_cohort_overview.png",     f"{BASE}/Cohort_Overview"),
    ("cohortiq_3_cluster_profiles.png",    f"{BASE}/Cluster_Profiles"),
    ("cohortiq_4_course_comparison.png",   f"{BASE}/Course_Comparison"),
    ("cohortiq_5_cluster_explorer.png",    f"{BASE}/Cluster_Explorer"),
    ("cohortiq_6_recommendations.png",     f"{BASE}/Recommendations"),
]


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=2,
        )
        page = await ctx.new_page()
        for name, url in PAGES:
            print(f"→ {url}")
            try:
                await page.goto(url, wait_until="networkidle", timeout=60_000)
            except Exception as e:
                print(f"   retrying ({e})")
                await page.goto(url, wait_until="domcontentloaded", timeout=60_000)
            await page.wait_for_timeout(4500)
            target = OUT / name
            await page.screenshot(path=str(target), full_page=True)
            print(f"   wrote {target.relative_to(ROOT)}")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
