-- =====================================================
-- BLUESTOCK MUTUAL FUND ANALYSIS
-- 10 ANALYTICAL SQL QUERIES
-- =====================================================


-- 1. TOP 5 FUNDS BY AUM

SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    p.aum_crore
FROM fact_performance p
JOIN dim_fund f
    ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;


-- 2. AVERAGE NAV PER MONTH

SELECT
    strftime('%Y-%m', date_key) AS month,
    ROUND(AVG(nav), 4) AS average_nav
FROM fact_nav
GROUP BY strftime('%Y-%m', date_key)
ORDER BY month;


-- 3. SIP INFLOW YEAR-ON-YEAR GROWTH

SELECT
    month,
    sip_inflow_crore,
    yoy_growth_pct
FROM "04_monthly_sip_inflows"
ORDER BY month;


-- 4. TRANSACTION COUNT BY STATE

SELECT
    state,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC;


-- 5. FUNDS WITH EXPENSE RATIO BELOW 1%

SELECT
    amfi_code,
    scheme_name,
    fund_house,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct ASC;


-- 6. TOP 10 FUNDS BY 3-YEAR RETURNS

SELECT
    f.scheme_name,
    f.fund_house,
    p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f
    ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 10;


-- 7. AVERAGE TRANSACTION AMOUNT BY TYPE

SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    ROUND(AVG(amount_inr), 2) AS average_amount,
    ROUND(SUM(amount_inr), 2) AS total_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount DESC;


-- 8. NUMBER OF FUNDS BY CATEGORY

SELECT
    category,
    COUNT(*) AS total_funds
FROM dim_fund
GROUP BY category
ORDER BY total_funds DESC;


-- 9. TOP 10 STOCKS BY PORTFOLIO WEIGHT

SELECT
    stock_symbol,
    stock_name,
    sector,
    ROUND(AVG(weight_pct), 2) AS average_weight
FROM "09_portfolio_holdings"
GROUP BY stock_symbol, stock_name, sector
ORDER BY average_weight DESC
LIMIT 10;


-- 10. BENCHMARK INDEX PERFORMANCE

WITH ranked AS (
    SELECT
        index_name,
        date,
        close_value,

        ROW_NUMBER() OVER (
            PARTITION BY index_name
            ORDER BY date ASC
        ) AS first_rank,

        ROW_NUMBER() OVER (
            PARTITION BY index_name
            ORDER BY date DESC
        ) AS last_rank

    FROM "10_benchmark_indices"
),

first_last AS (
    SELECT
        index_name,

        MAX(
            CASE WHEN first_rank = 1
            THEN close_value END
        ) AS starting_value,

        MAX(
            CASE WHEN last_rank = 1
            THEN close_value END
        ) AS ending_value

    FROM ranked
    GROUP BY index_name
)

SELECT
    index_name,
    starting_value,
    ending_value,

    ROUND(
        (ending_value - starting_value)
        * 100.0 / starting_value,
        2
    ) AS percentage_change

FROM first_last
ORDER BY percentage_change DESC;


-- =====================================================
-- END OF SQL QUERIES
-- =====================================================