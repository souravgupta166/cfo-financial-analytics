{{
    config(
        materialized='view'
    )
}}

-- Intermediate monthly finance analytics
-- Source: staging.stg_finance_performance
-- Grain: One business segment per reporting month
-- Data classification: SYNTHETIC

WITH historical_metrics AS (

    SELECT
        *,

        LAG(revenue_usd, 1) OVER (
            PARTITION BY business_segment
            ORDER BY reporting_month
        ) AS previous_month_revenue_usd,

        LAG(revenue_usd, 12) OVER (
            PARTITION BY business_segment
            ORDER BY reporting_month
        ) AS previous_year_revenue_usd,

        LAG(operating_profit_usd, 1) OVER (
            PARTITION BY business_segment
            ORDER BY reporting_month
        ) AS previous_month_profit_usd

    FROM {{ ref('stg_finance_performance') }}

),

growth_metrics AS (

    SELECT
        *,

        ROUND(
            100.0 * (revenue_usd - previous_month_revenue_usd)
            / NULLIF(previous_month_revenue_usd, 0),
            2
        ) AS revenue_growth_mom_pct,

        ROUND(
            100.0 * (revenue_usd - previous_year_revenue_usd)
            / NULLIF(previous_year_revenue_usd, 0),
            2
        ) AS revenue_growth_yoy_pct,

        ROUND(
            100.0 * (operating_profit_usd - previous_month_profit_usd)
            / NULLIF(previous_month_profit_usd, 0),
            2
        ) AS operating_profit_growth_mom_pct,

        ROUND(
            100.0 * operating_profit_usd
            / NULLIF(revenue_usd, 0),
            2
        ) AS operating_profit_margin_pct

    FROM historical_metrics

)

SELECT *
FROM growth_metrics
