{{
    config(
        materialized='table'
    )
}}

-- Quarterly CFO reporting mart
-- Grain: One business segment per quarter
-- Currency: USD
-- Data classification: SYNTHETIC

WITH monthly_data AS (

    SELECT *
    FROM {{ ref('mart_cfo_finance_monthly') }}

),

quarterly_flows AS (

    SELECT
        DATE_TRUNC('quarter', reporting_month)::DATE AS quarter_start,
        business_segment,

        COUNT(*) AS months_in_quarter,

        -- Period flows: sum monthly values
        SUM(revenue_usd) AS revenue_usd,
        SUM(budget_revenue_usd) AS budget_revenue_usd,
        SUM(operating_expense_usd) AS operating_expense_usd,
        SUM(provision_for_credit_losses_usd)
            AS provision_for_credit_losses_usd,
        SUM(operating_profit_usd) AS operating_profit_usd,
        SUM(pre_tax_income_usd) AS pre_tax_income_usd

    FROM monthly_data
    GROUP BY 1, 2

),

quarterly_balances AS (

    SELECT
        DATE_TRUNC('quarter', reporting_month)::DATE AS quarter_start,
        business_segment,

        -- Point-in-time balances: take the latest month in the quarter
        deposits_usd,
        loans_usd,
        assets_under_management_usd

    FROM (
        SELECT
            reporting_month,
            business_segment,
            deposits_usd,
            loans_usd,
            assets_under_management_usd,

            ROW_NUMBER() OVER (
                PARTITION BY
                    DATE_TRUNC('quarter', reporting_month),
                    business_segment
                ORDER BY reporting_month DESC
            ) AS month_rank

        FROM monthly_data
    ) ranked

    WHERE month_rank = 1

),

quarterly_metrics AS (

    SELECT
        f.*,

        b.deposits_usd,
        b.loans_usd,
        b.assets_under_management_usd,

        f.revenue_usd - f.budget_revenue_usd
            AS revenue_variance_usd,

        ROUND(
            100.0 * (f.revenue_usd - f.budget_revenue_usd)
            / NULLIF(f.budget_revenue_usd, 0),
            2
        ) AS revenue_variance_pct,

        ROUND(
            100.0 * f.operating_profit_usd
            / NULLIF(f.revenue_usd, 0),
            2
        ) AS operating_profit_margin_pct,

        CASE
            WHEN f.months_in_quarter = 3 THEN 'COMPLETE'
            ELSE 'PARTIAL'
        END AS quarter_status

    FROM quarterly_flows f

    INNER JOIN quarterly_balances b
        ON f.quarter_start = b.quarter_start
        AND f.business_segment = b.business_segment

),

historical_metrics AS (

    SELECT
        *,

        LAG(revenue_usd, 1) OVER (
            PARTITION BY business_segment
            ORDER BY quarter_start
        ) AS previous_quarter_revenue_usd,

        LAG(revenue_usd, 4) OVER (
            PARTITION BY business_segment
            ORDER BY quarter_start
        ) AS previous_year_quarter_revenue_usd,

        LAG(months_in_quarter, 1) OVER (
            PARTITION BY business_segment
            ORDER BY quarter_start
        ) AS previous_quarter_months,

        LAG(months_in_quarter, 4) OVER (
            PARTITION BY business_segment
            ORDER BY quarter_start
        ) AS previous_year_quarter_months

    FROM quarterly_metrics

)

SELECT
    quarter_start,
    EXTRACT(YEAR FROM quarter_start)::INTEGER AS reporting_year,
    EXTRACT(QUARTER FROM quarter_start)::INTEGER AS reporting_quarter,
    'Q' || EXTRACT(QUARTER FROM quarter_start)::INTEGER
        || '-' || EXTRACT(YEAR FROM quarter_start)::INTEGER
        AS reporting_period,

    business_segment,
    months_in_quarter,
    quarter_status,

    revenue_usd,
    budget_revenue_usd,
    revenue_variance_usd,
    revenue_variance_pct,

    operating_expense_usd,
    provision_for_credit_losses_usd,
    operating_profit_usd,
    pre_tax_income_usd,
    operating_profit_margin_pct,

    deposits_usd,
    loans_usd,
    assets_under_management_usd,

    CASE
        WHEN months_in_quarter = 3
         AND previous_quarter_months = 3
        THEN ROUND(
            100.0 * (revenue_usd - previous_quarter_revenue_usd)
            / NULLIF(previous_quarter_revenue_usd, 0),
            2
        )
    END AS revenue_growth_qoq_pct,

    CASE
        WHEN months_in_quarter = 3
         AND previous_year_quarter_months = 3
        THEN ROUND(
            100.0 * (revenue_usd - previous_year_quarter_revenue_usd)
            / NULLIF(previous_year_quarter_revenue_usd, 0),
            2
        )
    END AS revenue_growth_yoy_pct,

    CASE
        WHEN revenue_variance_usd > 0 THEN 'ABOVE BUDGET'
        WHEN revenue_variance_usd < 0 THEN 'BELOW BUDGET'
        ELSE 'ON BUDGET'
    END AS budget_performance_status,

    'SYNTHETIC' AS data_classification

FROM historical_metrics
