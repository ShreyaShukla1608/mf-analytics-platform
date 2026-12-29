PRAGMA foreign_keys = OFF;

CREATE TABLE IF NOT EXISTS dim_fund_master (
    amfi_code INTEGER PRIMARY KEY,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    plan TEXT
);

CREATE TABLE IF NOT EXISTS fact_scheme_performance (
    amfi_code INTEGER PRIMARY KEY,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    plan TEXT,
    return_1yr_pct REAL,
    return_3yr_pct REAL,
    return_5yr_pct REAL,
    benchmark_3yr_pct REAL,
    alpha REAL,
    beta REAL,
    sharpe_ratio REAL,
    sortino_ratio REAL,
    std_dev_ann_pct REAL,
    max_drawdown_pct REAL,
    aum_crore REAL,
    expense_ratio_pct REAL,
    morningstar_rating INTEGER,
    risk_grade TEXT
);

CREATE TABLE IF NOT EXISTS fact_nav_history (
    date TEXT NOT NULL,
    amfi_code INTEGER NOT NULL,
    nav REAL
);

CREATE TABLE IF NOT EXISTS fact_aum_by_fund_house (
    amc_name TEXT,
    period TEXT,
    aum_value REAL
);

CREATE TABLE IF NOT EXISTS fact_monthly_sip_inflows (
    date TEXT,
    sip_inflow_crore REAL
);

CREATE TABLE IF NOT EXISTS fact_category_inflows (
    category TEXT,
    period TEXT,
    net_inflow REAL
);

CREATE TABLE IF NOT EXISTS fact_industry_folio_count (
    date TEXT,
    folio_count_crore REAL
);

CREATE TABLE IF NOT EXISTS fact_investor_transactions (
    amfi_code INTEGER,
    scheme_name TEXT,
    fund_house TEXT,
    category TEXT,
    plan TEXT,
    risk_grade TEXT,
    sharpe_ratio REAL
);

CREATE TABLE IF NOT EXISTS fact_portfolio_holdings (
    amfi_code INTEGER,
    sector TEXT,
    weight_pct REAL
);

CREATE TABLE IF NOT EXISTS fact_benchmark_indices (
    date TEXT NOT NULL,
    index_name TEXT NOT NULL,
    close_value REAL
);

CREATE INDEX IF NOT EXISTS idx_nav_code_date ON fact_nav_history (amfi_code, date);
CREATE INDEX IF NOT EXISTS idx_bench_name_date ON fact_benchmark_indices (index_name, date);
CREATE INDEX IF NOT EXISTS idx_perf_code ON fact_scheme_performance (amfi_code);
CREATE INDEX IF NOT EXISTS idx_holdings_code ON fact_portfolio_holdings (amfi_code);