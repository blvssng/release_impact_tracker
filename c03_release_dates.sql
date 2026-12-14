-- name: Release dates in the future or before 2000
-- severity: critical
SELECT release_id, title, release_date FROM mart.dim_release
WHERE release_date > current_date + 1 OR release_date < DATE '2000-01-01';
