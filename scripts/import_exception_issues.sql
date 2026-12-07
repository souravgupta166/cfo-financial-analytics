INSERT INTO audit.exception_issues (
    issue_id,
    period_start,
    business_segment,
    exception_type,
    exception_severity,
    financial_impact_usd,
    issue_owner,
    resolution_status,
    data_classification
)
SELECT
    exception_record_id,
    period_start,
    business_segment,
    exception_type,
    exception_severity,
    total_financial_difference_usd,
    'UNASSIGNED',
    'OPEN',
    'SYNTHETIC'
FROM marts.mart_reconciliation_exceptions

ON CONFLICT (issue_id) DO NOTHING;
