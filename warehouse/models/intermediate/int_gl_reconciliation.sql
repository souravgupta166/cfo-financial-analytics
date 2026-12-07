{{
    config(
        materialized='table'
    )
}}

-- Synthetic GL-to-finance reporting reconciliation
-- Grain: One source/reporting record ID
-- Data classification: SYNTHETIC

WITH source_duplicates AS (

    SELECT
        record_id,
        COUNT(*) AS source_record_count
    FROM {{ source('raw', 'gl_reconciliation_source') }}
    GROUP BY record_id

),

source_deduplicated AS (

    SELECT
        record_id,
        period_start,
        business_segment,
        source_revenue_usd,
        source_operating_expense_usd,
        source_system,
        data_classification

    FROM (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY record_id
                ORDER BY period_start
            ) AS row_num
        FROM {{ source('raw', 'gl_reconciliation_source') }}
    ) ranked

    WHERE row_num = 1

),

reporting_data AS (

    SELECT
        record_id,
        period_start,
        business_segment,
        revenue_usd AS reported_revenue_usd,
        operating_expense_usd AS reported_operating_expense_usd

    FROM {{ ref('mart_cfo_finance_monthly') }}

),

reconciliation AS (

    SELECT
        COALESCE(r.record_id, s.record_id) AS record_id,
        COALESCE(r.period_start, s.period_start) AS period_start,
        COALESCE(r.business_segment, s.business_segment) AS business_segment,

        s.source_system,
        s.data_classification,

        COALESCE(d.source_record_count, 0) AS source_record_count,

        s.source_revenue_usd,
        r.reported_revenue_usd,

        s.source_operating_expense_usd,
        r.reported_operating_expense_usd,

        CASE
            WHEN s.record_id IS NULL THEN 'MISSING_SOURCE'
            WHEN r.record_id IS NULL THEN 'MISSING_REPORTING'
            WHEN d.source_record_count > 1 THEN 'DUPLICATE_SOURCE'
            WHEN s.source_revenue_usd <> r.reported_revenue_usd
                THEN 'REVENUE_MISMATCH'
            WHEN s.source_operating_expense_usd
                <> r.reported_operating_expense_usd
                THEN 'EXPENSE_MISMATCH'
            ELSE 'MATCHED'
        END AS reconciliation_status,

        COALESCE(
            ABS(s.source_revenue_usd - r.reported_revenue_usd), 0
        ) AS revenue_difference_usd,

        COALESCE(
            ABS(
                s.source_operating_expense_usd
                - r.reported_operating_expense_usd
            ), 0
        ) AS expense_difference_usd

    FROM reporting_data r

    FULL OUTER JOIN source_deduplicated s
        ON r.record_id = s.record_id

    LEFT JOIN source_duplicates d
        ON COALESCE(r.record_id, s.record_id) = d.record_id

)

SELECT
    *,

    CASE
        WHEN reconciliation_status = 'MATCHED' THEN 'NONE'
        WHEN reconciliation_status IN (
            'MISSING_SOURCE',
            'MISSING_REPORTING',
            'DUPLICATE_SOURCE'
        ) THEN 'HIGH'
        WHEN revenue_difference_usd >= 1000000
          OR expense_difference_usd >= 1000000 THEN 'HIGH'
        ELSE 'MEDIUM'
    END AS exception_severity,

    CASE
        WHEN reconciliation_status = 'MATCHED' THEN 'NO ACTION'
        ELSE 'INVESTIGATION REQUIRED'
    END AS resolution_status

FROM reconciliation
