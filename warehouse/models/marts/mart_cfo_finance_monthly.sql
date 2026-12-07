{{
    config(
        materialized='table'
    )
}}

-- Executive monthly finance reporting mart
-- Grain: One business segment per reporting month
-- Currency: USD
-- Data classification: SYNTHETIC

SELECT
    record_id,
    period_start,
    reporting_month,

    EXTRACT(YEAR FROM reporting_month)::INTEGER AS reporting_year,
    EXTRACT(QUARTER FROM reporting_month)::INTEGER AS reporting_quarter,
    TO_CHAR(reporting_month, 'YYYY-MM') AS reporting_period,

    business_segment,

    -- Financial performance
    revenue_usd,
    budget_revenue_usd,
    revenue_variance_usd,
    revenue_variance_pct,

    -- Costs and profitability
    operating_expense_usd,
    provision_for_credit_losses_usd,
    operating_profit_usd,
    pre_tax_income_usd,
    operating_expense_ratio_pct,
    operating_profit_margin_pct,

    -- Portfolio balances
    deposits_usd,
    loans_usd,
    assets_under_management_usd,

    -- Growth indicators
    revenue_growth_mom_pct,
    revenue_growth_yoy_pct,
    operating_profit_growth_mom_pct,

    -- Management reporting indicators
    CASE
        WHEN revenue_variance_usd > 0 THEN 'ABOVE BUDGET'
        WHEN revenue_variance_usd < 0 THEN 'BELOW BUDGET'
        ELSE 'ON BUDGET'
    END AS budget_performance_status,

    CASE
        WHEN revenue_variance_pct <= -5 THEN 'CRITICAL'
        WHEN revenue_variance_pct < 0 THEN 'BELOW TARGET'
        WHEN revenue_variance_pct >= 5 THEN 'OUTPERFORMING'
        ELSE 'ON TRACK'
    END AS performance_indicator,

    'SYNTHETIC' AS data_classification

FROM {{ ref('int_finance_performance') }}
