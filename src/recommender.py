from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
REPORTS_DIR = ROOT / "reports"

def recommend_funds(risk_appetite: str = "Moderate", top_n: int = 3) -> pd.DataFrame:
    master_df = pd.read_csv(RAW_DIR / "01_fund_master.csv")
    nav_long = pd.read_csv(RAW_DIR / "02_nav_history.csv", parse_dates=["date"])

    nav_df = (
        nav_long.dropna(subset=["date", "amfi_code", "nav"])
        .pivot_table(index="date", columns="amfi_code", values="nav", aggfunc="last")
        .sort_index()
    )
    daily_ret = nav_df.pct_change().dropna(how="all")
    sharpe = (daily_ret.mean() / daily_ret.std()) * np.sqrt(252)

    score_df = master_df.copy()
    score_df["sharpe_ratio"] = score_df["amfi_code"].map(sharpe)

    risk_col = next((c for c in score_df.columns if "risk" in c.lower()), None)
    if risk_col:
        filtered = score_df[score_df[risk_col].astype(str).str.contains(risk_appetite, case=False, na=False)]
        if len(filtered) >= top_n:
            score_df = filtered

    cols = [c for c in ["amfi_code", "scheme_name", "category", risk_col, "sharpe_ratio"] if c and c in score_df.columns]
    return score_df.sort_values("sharpe_ratio", ascending=False)[cols].head(top_n)

if __name__ == "__main__":
    appetite = input("Enter risk appetite (Low / Moderate / High): ").strip() or "Moderate"
    print(f"\nTop 3 Recommended Funds ({appetite} Risk):")
    print(recommend_funds(appetite, top_n=3).to_string(index=False))