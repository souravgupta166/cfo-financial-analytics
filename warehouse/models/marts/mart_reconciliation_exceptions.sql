{{
    config(
        materialized='table'
    )
}}

-- CFO reconciliation exceptions reporting mart
-- Data classification: SYNTHETIC

SELECT
    record_id AS exception_record_id,
    period_start,
    business_segment,

    reconciliation_status AS exception_type,
    exception_severity,

    source_record_count,

    source_revenue_usd,
    reported_revenue_usd,
    revenue_difference_usd,

    source_operating_expense_usd,
    reported_operating_expense_usd,
    expense_difference_usd,

    revenue_difference_usd + expense_difference_usd
        AS total_financial_difference_usd,

    CASE
        WHEN reconciliation_status = 'MISSING_SOURCE'
            THEN 'Investigate missing general ledger record'
        WHEN reconciliation_status = 'DUPLICATE_SOURCE'
            THEN 'Investigate duplicate general ledger record'
        WHEN reconciliation_status = 'REVENUE_MISMATCH'
            THEN 'Review revenue mapping and source amount'
        WHEN reconciliation_status = 'EXPENSE_MISMATCH'
            THEN 'Review operating expense mapping and source amount'
        ELSE 'No action required'
    END AS recommended_action,

    'UNASSIGNED' AS issue_owner,
    CASE
        WHEN reconciliation_status = 'MATCHED' THEN 'CLOSED'
        ELSE 'OPEN'
    END AS resolution_status,

    CURRENT_TIMESTAMP AS generated_at,
    'SYNTHETIC' AS data_classification

FROM {{ ref('int_gl_reconciliation') }}

WHERE reconciliation_status <> 'MATCHED'
