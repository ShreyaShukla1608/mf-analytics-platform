# Bluestock MF Analytics Platform — Data Dictionary

**Database:** `sql/bluestock_mf.db` (SQLite)  
**Schema:** Star Schema (`dim_fund`, `dim_date`, `fact_nav`, `fact_transactions`, `fact_performance`, `fact_aum`, plus supporting industry/benchmark tables)  
**Last Updated:** December 2026

---

## 1. `dim_fund` (Dimension Table)
* **Source CSV:** `01_fund_master.csv`
* **Grain:** One row per mutual fund scheme (`amfi_code`)
* **Row Count:** 40

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK | Unique AMFI scheme identifier code. |
| `fund_house` | TEXT | — | Asset Management Company (AMC) managing the scheme (10 AMCs). |
| `scheme_name` | TEXT | — | Official full name of the mutual fund scheme. |
| `category` | TEXT | — | Broad asset class (`Equity`, `Debt`). |
| `sub_category` | TEXT | — | Specific SEBI sub-category (e.g., `Large Cap`, `Mid Cap`, `Liquid`). |
| `plan` | TEXT | — | Distribution plan type (`Regular`, `Direct`). |
| `launch_date` | TEXT | — | Scheme inception date (`YYYY-MM-DD`). |
| `benchmark` | TEXT | — | Official benchmark index (e.g., `NIFTY 100 TRI`). |
| `expense_ratio_pct` | REAL | — | Annual Total Expense Ratio (%) charged by the AMC. |
| `exit_load_pct` | REAL | — | Exit load fee (%) charged on early redemption. |
| `min_sip_amount` | INTEGER | — | Minimum monthly SIP investment amount (INR). |
| `min_lumpsum_amount` | INTEGER | — | Minimum one-time lumpsum investment amount (INR). |
| `fund_manager` | TEXT | — | Lead fund manager assigned to the scheme. |
| `risk_category` | TEXT | — | Riskometer rating (`Low`, `Moderate`, `Moderately High`, `High`, `Very High`). |
| `sebi_category_code` | TEXT | — | Internal/SEBI category classification code (e.g., `EC01`, `DC02`). |

---

## 2. `dim_date` (Dimension Table)
* **Source:** Derived in `etl_pipeline.py` from `fact_nav` and `fact_transactions` date ranges
* **Grain:** One row per calendar date

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `date_id` | INTEGER | PK | Surrogate integer key in `YYYYMMDD` format. |
| `full_date` | TEXT | UNIQUE | Calendar date in `YYYY-MM-DD` format. |
| `year` | INTEGER | — | Calendar year (e.g., `2024`). |
| `quarter` | INTEGER | — | Calendar quarter (`1`–`4`). |
| `month` | INTEGER | — | Calendar month number (`1`–`12`). |
| `month_name` | TEXT | — | Abbreviated month name (`Jan`–`Dec`). |
| `day_of_week` | INTEGER | — | Day of week (`0` = Monday, `6` = Sunday). |
| `is_weekend` | INTEGER | — | Flag: `1` for Saturday/Sunday, `0` for weekday. |

---

## 3. `fact_nav` (Fact Table)
* **Source CSV:** `02_nav_history.csv`
* **Grain:** One row per scheme per calendar day (`amfi_code`, `date`)
* **Cleaning Rules:** Dates parsed to `YYYY-MM-DD`, duplicates dropped, sorted by `amfi_code` + `date`, missing weekend/holiday NAVs forward-filled (`ffill`), validated `nav > 0`.

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK, FK | Links to `dim_fund.amfi_code`. |
| `date` | TEXT | PK | Trading/calendar date (`YYYY-MM-DD`). |
| `nav` | REAL | — | Net Asset Value per unit in INR (validated `> 0`). |

---

## 4. `fact_transactions` (Fact Table)
* **Source CSV:** `08_investor_transactions.csv`
* **Grain:** One row per investor transaction
* **Row Count:** 32,778
* **Cleaning Rules:** `transaction_type` standardized (`SIP`, `Lumpsum`, `Redemption`), `kyc_status` standardized (`Verified`, `Pending`), validated `amount_inr > 0`, date parsed to `YYYY-MM-DD`.

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `investor_id` | TEXT | — | Unique anonymized investor identifier (e.g., `INV003054`). |
| `transaction_date` | TEXT | — | Date of transaction (`YYYY-MM-DD`). |
| `amfi_code` | INTEGER | FK | Links to `dim_fund.amfi_code`. |
| `transaction_type` | TEXT | — | Standardized transaction type: `SIP`, `Lumpsum`, or `Redemption`. |
| `amount_inr` | REAL | — | Transaction value in Indian Rupees (`> 0`). |
| `state` | TEXT | — | Investor state of residence. |
| `city` | TEXT | — | Investor city of residence. |
| `city_tier` | TEXT | — | AMFI city classification (`T30` = top 30 cities, `B30` = beyond top 30). |
| `age_group` | TEXT | — | Investor age bracket (e.g., `18-25`, `56+`). |
| `gender` | TEXT | — | Investor gender. |
| `annual_income_lakh` | REAL | — | Reported annual income in INR Lakhs. |
| `payment_mode` | TEXT | — | Payment method used (`UPI`, `NetBanking`, `Cheque`, etc.). |
| `kyc_status` | TEXT | — | KYC compliance status: `Verified` or `Pending`. |

---

## 5. `fact_performance` (Fact Table)
* **Source CSV:** `07_scheme_performance.csv` *(fallback populated from `01_fund_master.csv` until source file is available)*
* **Grain:** One row per scheme (`amfi_code`)
* **Cleaning Rules:** Return columns coerced to numeric; `expense_ratio_flag` marks values outside `0.1% – 2.5%`.

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK, FK | Links to `dim_fund.amfi_code`. |
| `expense_ratio_pct` | REAL | — | Scheme annual expense ratio (%). |
| `return_1y_pct` | REAL | — | 1-year annualized return (%). |
| `return_3y_pct` | REAL | — | 3-year annualized return (CAGR, %). |
| `return_5y_pct` | REAL | — | 5-year annualized return (CAGR, %). |
| `expense_ratio_flag` | INTEGER | — | Data quality flag: `1` if expense ratio is outside `0.1%–2.5%`, else `0`. |

---

## 6. `fact_aum` (Fact Table)
* **Source CSV:** `03_aum_by_fund_house.csv`
* **Grain:** One row per AMC per reporting date (`date`, `fund_house`)
* **Row Count:** 90

| Column | Data Type | Key | Business Definition |
| :--- | :--- | :--- | :--- |
| `date` | TEXT | PK | Quarterly/periodic reporting date (`YYYY-MM-DD`). |
| `fund_house` | TEXT | PK | Name of the Asset Management Company (AMC). |
| `aum_lakh_crore` | REAL | — | Assets Under Management in INR Lakh Crores. |
| `aum_crore` | REAL | — | Assets Under Management in INR Crores. |
| `num_schemes` | INTEGER | — | Total number of active schemes managed by the AMC. |

---

## 7. Supporting Tables

### `fact_sip_monthly` (`04_monthly_sip_inflows.csv` — 48 rows)
* `month` (TEXT): Reporting month (`YYYY-MM`).
* `sip_inflow_crore` (INTEGER): Total industry monthly SIP inflow (INR Cr).
* `active_sip_accounts_crore` (REAL): Active SIP accounts (Crores).
* `new_sip_accounts_lakh` (REAL): Newly registered SIP accounts (Lakhs).
* `sip_aum_lakh_crore` (REAL): Total SIP AUM (INR Lakh Cr).
* `yoy_growth_pct` (REAL): Year-over-Year SIP inflow growth (%). *(12 nulls in 2022 are expected base-year values.)*

### `fact_category_inflows` (`05_category_inflows.csv` — 144 rows)
* `month` (TEXT): Reporting month (`YYYY-MM`).
* `category` (TEXT): Mutual fund category (e.g., `Large Cap`, `Mid Cap`).
* `net_inflow_crore` (REAL): Net monthly inflow/outflow (INR Cr).

### `fact_industry_folios` (`06_industry_folio_count.csv` — 21 rows)
* `month` (TEXT): Reporting month (`YYYY-MM`).
* `total_folios_crore`, `equity_folios_crore`, `debt_folios_crore`, `hybrid_folios_crore`, `others_folios_crore` (REAL): Folio counts by category (Crores).

### `fact_holdings` (`09_portfolio_holdings.csv` — 322 rows)
* `amfi_code` (INTEGER, FK), `stock_symbol` (TEXT), `stock_name` (TEXT), `sector` (TEXT), `weight_pct` (REAL), `market_value_cr` (REAL), `current_price_inr` (REAL), `portfolio_date` (TEXT).

### `fact_benchmark` (`10_benchmark_indices.csv` — 8,050 rows)
* `date` (TEXT), `index_name` (TEXT, e.g., `NIFTY50`), `close_value` (REAL).