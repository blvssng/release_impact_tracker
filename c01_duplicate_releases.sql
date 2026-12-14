-- name: Duplicate release ids in mart.dim_release
-- severity: critical
SELECT release_id, count(*) AS n FROM mart.dim_release GROUP BY 1 HAVING count(*) > 1;
