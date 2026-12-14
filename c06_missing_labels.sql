-- name: More than 30% of releases have no label
-- severity: warn
SELECT round(100.0 * count(*) FILTER (WHERE label IS NULL) / count(*), 1) AS pct_missing
FROM mart.dim_release HAVING count(*) FILTER (WHERE label IS NULL) > 0.3 * count(*);
