
SELECT 'fund_master' AS table_name, COUNT(*) AS row_count FROM fund_master
UNION ALL
SELECT 'nav_history', COUNT(*) FROM nav_history
UNION ALL
SELECT 'aum_by_fund_house', COUNT(*) FROM aum_by_fund_house
UNION ALL
SELECT 'monthly_sip_inflows', COUNT(*) FROM monthly_sip_inflows
UNION ALL
SELECT 'category_inflows', COUNT(*) FROM category_inflows
UNION ALL
SELECT 'industry_folio_count', COUNT(*) FROM industry_folio_count
UNION ALL
SELECT 'scheme_performance', COUNT(*) FROM scheme_performance
UNION ALL
SELECT 'investor_transactions', COUNT(*) FROM investor_transactions
UNION ALL
SELECT 'portfolio_holdings', COUNT(*) FROM portfolio_holdings
UNION ALL
SELECT 'benchmark_indices', COUNT(*) FROM benchmark_indices;


SELECT
    COUNT(DISTINCT amc_name) AS total_amcs,
    COUNT(DISTINCT scheme_code) AS total_schemes
FROM fund_master;


SELECT
    scheme_code,
    MIN(date) AS min_nav_date,
    MAX(date) AS max_nav_date,
    COUNT(*) AS nav_observations
FROM nav_history
GROUP BY scheme_code
ORDER BY nav_observations DESC;


SELECT
    amc_name,
    aum_cr
FROM aum_by_fund_house
ORDER BY aum_cr DESC
LIMIT 10;


SELECT
    month,
    sip_inflow_cr
FROM monthly_sip_inflows
ORDER BY month ASC;


SELECT
    category,
    SUM(inflow_cr) AS total_inflow_cr
FROM category_inflows
GROUP BY category
ORDER BY total_inflow_cr DESC;


SELECT
    scheme_code,
    scheme_name,
    category,
    return_1y_pct,
    return_3y_pct,
    expense_ratio_pct
FROM scheme_performance
ORDER BY return_3y_pct DESC
LIMIT 10;


SELECT
    sector,
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct,
    COUNT(DISTINCT scheme_code) AS schemes_exposed
FROM portfolio_holdings
GROUP BY sector
ORDER BY avg_weight_pct DESC;