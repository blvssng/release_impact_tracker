-- Dashboard feeds: last 365 days of attention per artist, plus release markers with measured uplift.
CREATE OR REPLACE TABLE rpt.timeline AS
SELECT f.artist_id, n.artist_name, f.view_date, f.views
FROM mart.fact_daily_attention f JOIN mart.dim_artist n USING (artist_id)
WHERE f.view_date > (SELECT max(view_date) FROM mart.fact_daily_attention) - 365;

CREATE OR REPLACE TABLE rpt.release_markers AS
SELECT d.artist_id, d.title, d.release_date, d.record_type, d.label_group,
       w.uplift_ratio, w.has_usable_window AND w.is_clean_window AS analysable
FROM mart.dim_release d JOIN mart.fact_release_window w USING (release_id)
WHERE d.release_date > (SELECT max(view_date) FROM mart.fact_daily_attention) - 365;
