{{
    config(
        materialized='view'
    )
}}

-- Source: raw.finance_performance
-- Classification: SYNTHETIC
-- Grain: One business segment per reporting month

WITH source_data AS (

    SELECT
        record_id::BIGINT AS record_id,
        period_start::DATE AS period_start,
        TRIM(business_segment) AS business_segment,

        revenue_usd::BIGINT AS revenue_usd,
        operating_expense_usd::BIGINT AS operating_expense_usd,
        provision_for_credit_losses_usd::BIGINT
            AS provision_for_credit_losses_usd,

        deposits_usd::BIGINT AS deposits_usd,
        loans_usd::BIGINT AS loans_usd,
        assets_under_management_usd::BIGINT
            AS assets_under_management_usd,

        budget_revenue_usd::BIGINT AS budget_revenue_usd

    FROM {{ source('raw', 'finance_performance') }}

),

calculated_metrics AS (

    SELECT
        *,

        DATE_TRUNC('month', period_start)::DATE AS reporting_month,

        revenue_usd - operating_expense_usd
            AS operating_profit_usd,

        revenue_usd
            - operating_expense_usd
            - provision_for_credit_losses_usd
            AS pre_tax_income_usd,

        revenue_usd - budget_revenue_usd
            AS revenue_variance_usd,

        ROUND(
            100.0 * (revenue_usd - budget_revenue_usd)
            / NULLIF(budget_revenue_usd, 0),
            2
        ) AS revenue_variance_pct,

        ROUND(
            100.0 * operating_expense_usd
            / NULLIF(revenue_usd, 0),
            2
        ) AS operating_expense_ratio_pct

    FROM source_data

)

SELECT *
FROM calculated_metrics
