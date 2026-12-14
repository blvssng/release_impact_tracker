-- name: Gaps of more than 3 missing days in an artist's pageview series
-- severity: warn
SELECT artist_id, prev_date, view_date, view_date - prev_date - 1 AS missing_days FROM (
    SELECT artist_id, view_date, LAG(view_date) OVER (PARTITION BY artist_id ORDER BY view_date) AS prev_date
    FROM mart.fact_daily_attention) WHERE view_date - prev_date > 4;
