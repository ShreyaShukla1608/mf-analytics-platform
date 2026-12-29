from __future__ import annotations

from pathlib import Path
import sqlite3
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "processed" / "mf_analytics.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"

FILE_TABLE_MAP: dict[str, str] = {
    "01_fund_master.csv": "dim_fund_master",
    "02_nav_history.csv": "fact_nav_history",
    "03_aum_by_fund_house.csv": "fact_aum_by_fund_house",
    "04_monthly_sip_inflows.csv": "fact_monthly_sip_inflows",
    "05_category_inflows.csv": "fact_category_inflows",
    "06_industry_folio_count.csv": "fact_industry_folio_count",
    "07_scheme_performance.csv": "fact_scheme_performance",
    "08_investor_transactions.csv": "fact_investor_transactions",
    "09_portfolio_holdings.csv": "fact_portfolio_holdings",
    "10_benchmark_indices.csv": "fact_benchmark_indices",
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [c.strip().lower().replace(" ", "_").replace("-", "_") for c in out.columns]
    return out


def resolve_raw_csv(filename: str) -> Path | None:
    direct = RAW_DIR / filename
    if direct.exists():
        return direct
    matches = sorted(RAW_DIR.glob(f"*{filename}"))
    return matches[-1] if matches else None


def load_sqlite(verbose: bool = True) -> Path:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        if SCHEMA_PATH.exists():
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        for filename, table_name in FILE_TABLE_MAP.items():
            csv_path = resolve_raw_csv(filename)
            if csv_path is None:
                if verbose:
                    print(f"[SKIP] {filename} not found in {RAW_DIR}")
                continue

            df = normalize_columns(pd.read_csv(csv_path))

            if "date" in df.columns:
                df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")

            if table_name in {"dim_fund_master", "fact_scheme_performance"} and "amfi_code" in df.columns:
                df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
                df = df.dropna(subset=["amfi_code"]).drop_duplicates(subset=["amfi_code"], keep="last")

            if table_name == "dim_fund_master":
                keep = [c for c in ["amfi_code", "scheme_name", "fund_house", "category", "plan"] if c in df.columns]
                if keep:
                    df = df[keep]

            df.to_sql(table_name, conn, if_exists="replace", index=False)
            if verbose:
                print(f"[OK] {table_name:28s} <- {csv_path.name} ({len(df):,} rows)")

        conn.commit()

        if verbose:
            print("\nSQLite Row Counts:")
            cur = conn.cursor()
            tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()
            for (t_name,) in tables:
                cnt = cur.execute(f"SELECT COUNT(*) FROM [{t_name}];").fetchone()[0]
                print(f"  - {t_name:28s}: {cnt:,}")
        return DB_PATH
    finally:
        conn.close()


def main() -> int:
    try:
        db = load_sqlite(verbose=True)
        print(f"\nSQLite database ready: {db}")
        return 0
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())