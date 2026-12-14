-- Analysis base: releases with a usable 28-day baseline and no other release within 7 days.
CREATE OR REPLACE VIEW rpt.analysable AS
SELECT d.release_id, d.artist_id, d.title, d.release_date, d.record_type, d.label_group,
       d.releases_prev_60d, d.release_day, w.baseline_avg, w.uplift_ratio, w.peak_multiple,
       w.incremental_views_28d, w.half_life_day
FROM mart.dim_release d
JOIN mart.fact_release_window w USING (release_id)
WHERE w.has_usable_window AND w.is_clean_window;
