from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def load_and_inspect(raw_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all project CSVs and print shape, dtypes, head, and anomalies."""
    data = {}
    for fname in EXPECTED_FILES:
        path = raw_dir / fname
        if not path.exists():
            print(f"[MISSING] {path}")
            continue

        df = pd.read_csv(path)
        data[fname] = df

        print("\n" + "=" * 75)
        print(f"FILE: {fname} | Shape: {df.shape}")
        print("Dtypes:\n", df.dtypes)
        print("\nHead(3):\n", df.head(3))

        nulls = df.isnull().sum()
        nulls = nulls[nulls > 0]
        dupes = df.duplicated().sum()
        print(f"\nDuplicate rows: {dupes}")
        print(f"Missing values: {dict(nulls) if len(nulls) > 0 else 'None'}")

    return data


def explore_fund_master(master_df: pd.DataFrame) -> None:
    """Explore unique fund houses, categories, sub-categories, risk grades, and SEBI codes."""
    print("\n" + "=" * 75)
    print("FUND MASTER EXPLORATION")
    for col in ["fund_house", "category", "sub_category", "plan", "risk_category", "sebi_category_code"]:
        print(f"\n{col} ({master_df[col].nunique()} unique):")
        print(master_df[col].value_counts().to_dict())


def validate_amfi_codes(master_df: pd.DataFrame, nav_df: pd.DataFrame) -> None:
    """Confirm every amfi_code in fund_master exists in nav_history."""
    master_codes = set(master_df["amfi_code"].astype(str).str.strip())
    nav_codes = set(nav_df["amfi_code"].astype(str).str.strip())

    missing_in_nav = sorted(master_codes - nav_codes)
    extra_in_nav = sorted(nav_codes - master_codes)

    print("\n" + "=" * 75)
    print("AMFI CODE VALIDATION")
    print(f"Unique amfi_code in fund_master: {len(master_codes)}")
    print(f"Unique amfi_code in nav_history: {len(nav_codes)}")
    print(f"Missing in nav_history: {len(missing_in_nav)} -> {missing_in_nav}")
    print(f"Extra in nav_history: {len(extra_in_nav)} -> {extra_in_nav}")
    print(f"NAV date range: {nav_df['date'].min()} to {nav_df['date'].max()}")

    summary = [
        "Day 1 Data Ingestion - Quality Summary",
        "=" * 40,
        f"Unique amfi_code in fund_master: {len(master_codes)}",
        f"Unique amfi_code in nav_history: {len(nav_codes)}",
        f"Missing in nav_history: {len(missing_in_nav)}",
        f"Extra in nav_history: {len(extra_in_nav)}",
        f"NAV date range: {nav_df['date'].min()} to {nav_df['date'].max()}",
        "",
        "Anomalies Noted:",
        "- 04_monthly_sip_inflows.csv: 12 NaN values in yoy_growth_pct (expected for base year 2022).",
        "- 01_fund_master.csv: sub_category contains both 'Index/ETF' and 'Index'.",
        "- 09_portfolio_holdings (1).csv was an exact duplicate and removed.",
        "- Date columns are currently string (object) dtype and will be converted to datetime in Day 2 ETL.",
    ]
    out_path = PROCESSED_DIR / "day1_data_quality_summary.txt"
    out_path.write_text("\n".join(summary), encoding="utf-8")
    print(f"\nSaved summary -> {out_path}")


def main() -> None:
    data = load_and_inspect(RAW_DIR)

    if "01_fund_master.csv" in data:
        explore_fund_master(data["01_fund_master.csv"])

    if "01_fund_master.csv" in data and "02_nav_history.csv" in data:
        validate_amfi_codes(data["01_fund_master.csv"], data["02_nav_history.csv"])


if __name__ == "__main__":
    main()