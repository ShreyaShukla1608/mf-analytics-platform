from __future__ import annotations

from pathlib import Path
import json
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

EXPECTED_FILES: list[str] = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def resolve_raw_csv(filename: str) -> Path | None:
    direct = RAW_DIR / filename
    if direct.exists():
        return direct
    matches = sorted(RAW_DIR.glob(f"*{filename}"))
    return matches[-1] if matches else None


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in out.columns]
    return out


def validate_all() -> dict[str, dict]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    report: dict[str, dict] = {}
    frames: dict[str, pd.DataFrame] = {}

    for fname in EXPECTED_FILES:
        path = resolve_raw_csv(fname)
        if path is None:
            report[fname] = {"status": "MISSING"}
            print(f"[MISSING] {fname}")
            continue

        df = normalize_columns(pd.read_csv(path))
        frames[fname] = df
        null_total = int(df.isna().sum().sum())
        dup_total = int(df.duplicated().sum())
        report[fname] = {
            "status": "OK",
            "resolved_file": path.name,
            "rows": int(len(df)),
            "cols": int(len(df.columns)),
            "nulls": null_total,
            "exact_duplicates": dup_total,
            "columns": list(df.columns),
        }
        print(f"[OK] {fname:30s} -> {path.name} | shape={df.shape} | nulls={null_total} | dups={dup_total}")

    if {"01_fund_master.csv", "07_scheme_performance.csv", "02_nav_history.csv"}.issubset(frames):
        master_codes = set(pd.to_numeric(frames["01_fund_master.csv"]["amfi_code"], errors="coerce").dropna().astype(int))
        perf_codes = set(pd.to_numeric(frames["07_scheme_performance.csv"]["amfi_code"], errors="coerce").dropna().astype(int))
        nav_codes = set(pd.to_numeric(frames["02_nav_history.csv"]["amfi_code"], errors="coerce").dropna().astype(int))
        overlap = {
            "master_count": len(master_codes),
            "perf_matched_master": len(perf_codes & master_codes),
            "nav_matched_master": len(nav_codes & master_codes),
            "perf_missing_from_master": sorted(perf_codes - master_codes),
            "nav_missing_from_master": sorted(nav_codes - master_codes),
        }
        report["_amfi_validation"] = overlap
        print("\nAMFI Cross-Check:", json.dumps(overlap, indent=2))

    report_path = PROCESSED_DIR / "ingestion_validation_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nSaved validation report: {report_path}")
    return report


def main() -> int:
    try:
        report = validate_all()
        missing = [k for k, v in report.items() if not k.startswith("_") and v.get("status") != "OK"]
        if missing:
            print(f"[ERROR] Missing required CSV files: {missing}", file=sys.stderr)
            return 1
        return 0
    except Exception as exc:
        print(f"[ERROR] Ingestion failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
