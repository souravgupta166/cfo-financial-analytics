SELECT
    quarter_start,
    business_segment,
    COUNT(*) AS duplicate_count
FROM {{ ref('mart_cfo_finance_quarterly') }}
GROUP BY quarter_start, business_segment
HAVING COUNT(*) > 1
