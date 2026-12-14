-- name: Fewer than half of releases have a usable measurement window
-- severity: warn
SELECT count(*) FILTER (WHERE has_usable_window) AS usable, count(*) AS total
FROM mart.fact_release_window HAVING count(*) FILTER (WHERE has_usable_window) < 0.5 * count(*);
