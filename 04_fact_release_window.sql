-- Mart: campaign measures for each release. Grain: one row per release.
--   baseline  = the 28 days before release day
--   uplift    = average daily views in days 0-6 divided by the baseline average
--   half-life = first day after the peak when views fall back below the halfway point
CREATE OR REPLACE TABLE mart.fact_release_window AS
WITH series AS (
    SELECT r.release_id, v.view_date - r.release_date AS day_offset, v.views
    FROM mart.dim_release r
    JOIN mart.fact_daily_attention v ON v.artist_id = r.artist_id
     AND v.view_date BETWEEN r.release_date - 28 AND r.release_date + 27
), agg AS (
    SELECT release_id,
           COUNT(*) FILTER (WHERE day_offset < 0)              AS baseline_days,
           AVG(views) FILTER (WHERE day_offset < 0)            AS baseline_avg,
           AVG(views) FILTER (WHERE day_offset BETWEEN 0 AND 6) AS wk1_avg,
           COUNT(*) FILTER (WHERE day_offset >= 0)             AS post_days,
           SUM(views) FILTER (WHERE day_offset >= 0)           AS post_total,
           MAX(views) FILTER (WHERE day_offset >= 0)           AS peak_views
    FROM series GROUP BY release_id
), peak AS (
    SELECT release_id, day_offset AS peak_day
    FROM series WHERE day_offset >= 0
    QUALIFY row_number() OVER (PARTITION BY release_id ORDER BY views DESC, day_offset) = 1
), decay AS (
    SELECT s.release_id, MIN(s.day_offset) AS half_life_day
    FROM series s JOIN peak p USING (release_id) JOIN agg a USING (release_id)
    WHERE s.day_offset > p.peak_day
      AND s.views <= a.baseline_avg + 0.5 * (a.peak_views - a.baseline_avg)
    GROUP BY s.release_id
)
SELECT r.release_id, r.artist_id, r.release_date,
       a.baseline_days, ROUND(a.baseline_avg, 1) AS baseline_avg, a.post_days,
       ROUND(a.wk1_avg, 1) AS wk1_avg, a.peak_views, p.peak_day,
       ROUND(a.wk1_avg / NULLIF(a.baseline_avg, 0), 3)    AS uplift_ratio,
       ROUND(a.peak_views / NULLIF(a.baseline_avg, 0), 2) AS peak_multiple,
       ROUND(a.post_total - a.baseline_avg * a.post_days) AS incremental_views_28d,
       d.half_life_day,
       (a.baseline_days >= 24 AND a.post_days >= 24 AND a.baseline_avg >= 50) AS has_usable_window,
       NOT EXISTS (SELECT 1 FROM mart.dim_release o                 -- another release within a week muddies the signal
                   WHERE o.artist_id = r.artist_id AND o.release_id <> r.release_id
                     AND abs(o.release_date - r.release_date) <= 7)  AS is_clean_window
FROM mart.dim_release r
LEFT JOIN agg a USING (release_id) LEFT JOIN peak p USING (release_id) LEFT JOIN decay d USING (release_id);
