-- name: Null or negative pageview counts
-- severity: critical
SELECT * FROM stg.pageviews WHERE views IS NULL OR views < 0 OR view_date IS NULL;
