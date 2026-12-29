from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    # Raw & DB
    ROOT / "data" / "raw" / "07_scheme_performance.csv",
    ROOT / "data" / "processed" / "mf_analytics.db",
    # Pipeline scripts
    ROOT / "src" / "data_ingestion.py",
    ROOT / "src" / "load_sqlite.py",
    ROOT / "src" / "recommender.py",
    # Notebooks & analytics outputs
    ROOT / "notebooks" / "Performance_Analytics.ipynb",
    ROOT / "notebooks" / "EDA_Analysis.ipynb",
    ROOT / "notebooks" / "Advanced_Analytics.ipynb",
    ROOT / "data" / "processed" / "fund_scorecard.csv",
    ROOT / "data" / "processed" / "alpha_beta.csv",
    ROOT / "data" / "processed" / "sector_hhi_concentration.csv",
    ROOT / "reports" / "var_cvar_report.csv",
    ROOT / "reports" / "benchmark_comparison.png",
    ROOT / "reports" / "rolling_sharpe_chart.png",
    # Dashboard deliverables
    ROOT / "bluestock_mf_dashboard.pbix",
    ROOT / "Dashboard.pdf",
    ROOT / "reports" / "dashboard" / "page1_industry_overview.png",
    ROOT / "reports" / "dashboard" / "page2_fund_performance.png",
    ROOT / "reports" / "dashboard" / "page3_investor_analytics.png",
    ROOT / "reports" / "dashboard" / "page4_sip_market_trends.png",
]


def main() -> int:
    present: list[str] = []
    missing: list[str] = []

    for path in REQUIRED_FILES:
        rel = str(path.relative_to(ROOT))
        if path.exists() and path.stat().st_size > 0:
            present.append(f"{rel} ({path.stat().st_size:,} bytes)")
        else:
            missing.append(rel)

    print(f"Present ({len(present)}/{len(REQUIRED_FILES)}):")
    for item in present:
        print(f"  [OK] {item}")

    if missing:
        print(f"\nMissing or empty ({len(missing)}):")
        for item in missing:
            print(f"  [MISSING] {item}")
        return 1

    print("\nAll pipeline, notebook, and dashboard deliverables are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())