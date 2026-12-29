from __future__ import annotations

from pathlib import Path
import argparse
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"


def resolve_perf_csv() -> Path:
    direct = RAW_DIR / "07_scheme_performance.csv"
    if direct.exists():
        return direct
    matches = sorted(RAW_DIR.glob("*07_scheme_performance.csv"))
    if matches:
        return matches[-1]
    raise FileNotFoundError(f"07_scheme_performance.csv not found in {RAW_DIR}")


def recommend_funds(
    risk_appetite: str = "Moderate",
    plan: str | None = None,
    top_n: int = 3,
) -> pd.DataFrame:
    df = pd.read_csv(resolve_perf_csv())
    df.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in df.columns]

    filtered = df.copy()
    if risk_appetite and "risk_grade" in filtered.columns:
        grade_matches = filtered[
            filtered["risk_grade"].astype(str).str.strip().str.lower() == risk_appetite.strip().lower()
        ]
        if grade_matches.empty:
            grade_matches = filtered[
                filtered["risk_grade"].astype(str).str.contains(risk_appetite.strip(), case=False, na=False)
            ]
        if not grade_matches.empty:
            filtered = grade_matches

    if plan and "plan" in filtered.columns:
        plan_matches = filtered[filtered["plan"].astype(str).str.contains(plan.strip(), case=False, na=False)]
        if not plan_matches.empty:
            filtered = plan_matches

    sort_cols = [c for c in ["sharpe_ratio", "sortino_ratio", "return_3yr_pct"] if c in filtered.columns]
    ranked = filtered.sort_values(by=sort_cols, ascending=[False] * len(sort_cols))

    output_cols = [
        c for c in [
            "amfi_code",
            "scheme_name",
            "fund_house",
            "category",
            "plan",
            "risk_grade",
            "morningstar_rating",
            "sharpe_ratio",
            "sortino_ratio",
            "return_1yr_pct",
            "return_3yr_pct",
            "max_drawdown_pct",
            "expense_ratio_pct",
            "aum_crore",
        ] if c in ranked.columns
    ]
    return ranked[output_cols].head(top_n).reset_index(drop=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Recommend mutual funds by risk appetite.")
    parser.add_argument("--risk", type=str, default=None, help="Low / Moderate / High / Very High")
    parser.add_argument("--plan", type=str, default=None, help="Direct / Regular (optional)")
    parser.add_argument("--top-n", type=int, default=3, help="Number of funds to return")
    args = parser.parse_args()

    risk = args.risk
    if risk is None:
        try:
            risk = input("Enter risk appetite (Low / Moderate / High / Very High) [Moderate]: ").strip() or "Moderate"
        except EOFError:
            risk = "Moderate"

    try:
        recs = recommend_funds(risk_appetite=risk, plan=args.plan, top_n=args.top_n)
        print(f"\nTop {len(recs)} Recommended Funds (Risk Appetite: {risk}):")
        print(recs.to_string(index=False))
        return 0
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())