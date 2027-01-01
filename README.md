# Mutual Fund Analytics Platform (Bluestock Fintech Capstone)

An end-to-end data engineering, quantitative analytics, and business intelligence platform covering **10 AMCs** and **40 mutual fund schemes**, built for reproducible analysis and executive reporting.

## Project Overview

This repository implements a 5-stage ETL and analytics workflow from raw CSV extracts (`01`–`10`) to SQLite relational storage, analytical exports (`fund_scorecard.csv`, `alpha_beta.csv`, `sector_hhi_concentration.csv`, `var_cvar_report.csv`), recommendation logic, a 4-page Power BI dashboard, the final report (`reports/Final_Report.pdf`), and the presentation deck (`Bluestock_MF_Presentation.pptx`).

### Key Engineering & Analytical Guardrails
- **Portable paths:** Uses `pathlib.Path` rather than hardcoded local paths.
- **Calendar hygiene:** Reindexes NAV series and applies `ffill()` after reindexing to handle weekends/holidays without artificial gaps.
- **Trading-day annualization:** Uses `252 / n_trading_days` for annualized risk/return metrics.
- **Unit discipline:** Separates `_cr`, `_lakh_cr`, and `_pct` fields so macro AUM and scheme-level AUM are never conflated.
- **Git hygiene:** Excludes binary SQLite files (`*.db`) via `.gitignore` while committing `sql/schema.sql` and `sql/queries.sql`.

## Repository Structure

```text
├── data/
│   ├── raw/                  # Raw CSV extracts (01 through 10)
│   └── processed/            # Analytical CSV exports & scorecards
├── src/
│   ├── data_ingestion.py     # Stage 1-2: ingestion, schema checks, hygiene
│   ├── load_sqlite.py        # Stage 3: SQLAlchemy load into mf_analytics.db
│   ├── recommender.py        # Fund scoring & recommendation logic
│   └── verify_dashboard_deliverables.py
├── sql/
│   ├── schema.sql            # SQLite DDL schema
│   └── queries.sql           # Validation & reporting SQL queries
├── dashboard/
│   └── bluestock_mf_dashboard.pbix
├── reports/
│   ├── Final_Report.pdf
│   ├── Dashboard.pdf
│   └── dashboard/            # Page 1-4 PNG captures
├── run_pipeline.py           # Master execution entrypoint
└── Bluestock_MF_Presentation.pptx