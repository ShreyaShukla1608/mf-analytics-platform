from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
SQL_DIR = ROOT / "sql"
DB_PATH = SQL_DIR / "bluestock_mf.db"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
SQL_DIR.mkdir(parents=True, exist_ok=True)


def clean_nav_history() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "02_nav_history.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.dropna(subset=["amfi_code", "date", "nav"])
    df = df[df["nav"] > 0].drop_duplicates(subset=["amfi_code", "date"]).sort_values(["amfi_code", "date"])

    # Forward-fill missing NAVs per scheme across calendar days for holiday/weekend continuity
    cleaned_parts = []
    for code, grp in df.groupby("amfi_code", sort=False):
        full_idx = pd.date_range(grp["date"].min(), grp["date"].max(), freq="D")
        g = grp.set_index("date").reindex(full_idx)
        g["amfi_code"] = code
        g["nav"] = g["nav"].ffill()
        g = g.reset_index().rename(columns={"index": "date"})
        g["date"] = g["date"].dt.strftime("%Y-%m-%d")
        cleaned_parts.append(g[["amfi_code", "date", "nav"]])

    out = pd.concat(cleaned_parts, ignore_index=True)
    out.to_csv(PROCESSED_DIR / "02_nav_history_clean.csv", index=False)
    return out


def clean_transactions() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "08_investor_transactions.csv")
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    type_map = {"sip": "SIP", "lumpsum": "Lumpsum", "redemption": "Redemption"}
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().str.lower().map(type_map)
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()

    valid_types = {"SIP", "Lumpsum", "Redemption"}
    valid_kyc = {"Verified", "Pending"}
    df = df[
        df["transaction_type"].isin(valid_types)
        & df["kyc_status"].isin(valid_kyc)
        & (df["amount_inr"] > 0)
    ].drop_duplicates()

    df.to_csv(PROCESSED_DIR / "08_investor_transactions_clean.csv", index=False)
    return df


def clean_scheme_performance(master_df: pd.DataFrame) -> pd.DataFrame:
    perf_path = RAW_DIR / "07_scheme_performance.csv"
    if perf_path.exists():
        df = pd.read_csv(perf_path)
        for col in df.columns:
            if col != "amfi_code":
                df[col] = pd.to_numeric(df[col], errors="coerce")
        if "expense_ratio_pct" in df.columns:
            df["expense_ratio_flag"] = ~df["expense_ratio_pct"].between(0.1, 2.5)
    else:
        # Fallback placeholder so schema/DB pipeline stays runnable until source CSV arrives
        df = master_df[["amfi_code", "expense_ratio_pct"]].copy()
        df["return_1y_pct"] = None
        df["return_3y_pct"] = None
        df["return_5y_pct"] = None
        df["expense_ratio_flag"] = ~df["expense_ratio_pct"].between(0.1, 2.5)

    df.to_csv(PROCESSED_DIR / "07_scheme_performance_clean.csv", index=False)
    return df


def main() -> None:
    master = pd.read_csv(RAW_DIR / "01_fund_master.csv")
    master["expense_ratio_pct"] = pd.to_numeric(master["expense_ratio_pct"], errors="coerce")
    master.to_csv(PROCESSED_DIR / "01_fund_master_clean.csv", index=False)

    nav_clean = clean_nav_history()
    tx_clean = clean_transactions()
    perf_clean = clean_scheme_performance(master)

    passthrough_map = {
        "03_aum_by_fund_house.csv": "fact_aum_raw",
        "04_monthly_sip_inflows.csv": "fact_sip_monthly",
        "05_category_inflows.csv": "fact_category_inflows",
        "06_industry_folio_count.csv": "fact_industry_folios",
        "09_portfolio_holdings.csv": "fact_holdings",
        "10_benchmark_indices.csv": "fact_benchmark",
    }

    cleaned_tables = {
        "dim_fund": master,
        "fact_nav": nav_clean,
        "fact_transactions": tx_clean,
        "fact_performance": perf_clean,
    }

    for fname, table_name in passthrough_map.items():
        src = RAW_DIR / fname
        if src.exists():
            df = pd.read_csv(src).drop_duplicates()
            df.to_csv(PROCESSED_DIR / fname.replace(".csv", "_clean.csv"), index=False)
            cleaned_tables[table_name] = df

    # Build dim_date from NAV + transaction dates
    dates = pd.to_datetime(
        pd.concat([nav_clean["date"], tx_clean["transaction_date"]], ignore_index=True).dropna().unique()
    ).sort_values()
    dim_date = pd.DataFrame({
        "date_id": dates.strftime("%Y%m%d").astype(int),
        "full_date": dates.strftime("%Y-%m-%d"),
        "year": dates.year,
        "quarter": dates.quarter,
        "month": dates.month,
        "month_name": dates.strftime("%b"),
        "day_of_week": dates.dayofweek,
        "is_weekend": dates.dayofweek.isin([5, 6]).astype(int),
    })
    dim_date.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)
    cleaned_tables["dim_date"] = dim_date

    engine = create_engine(f"sqlite:///{DB_PATH}")
    schema_file = SQL_DIR / "schema.sql"
    if schema_file.exists():
        with engine.begin() as conn:
            conn.execute(text("PRAGMA foreign_keys = OFF;"))
            for stmt in schema_file.read_text(encoding="utf-8").split(";"):
                if stmt.strip():
                    conn.execute(text(stmt))

    print("\n--- SQLite Row Count Verification ---")
    for table_name, df in cleaned_tables.items():
        df.to_sql(table_name, engine, if_exists="replace", index=False)
        with engine.connect() as conn:
            db_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
        print(f"{table_name:24s} | df={len(df):7d} | sqlite={db_count:7d}")


if __name__ == "__main__":
    main()