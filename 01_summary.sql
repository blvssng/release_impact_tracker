-- Headline numbers for the dashboard. "Meaningful lift" = first-week attention at least 25% above baseline.
CREATE OR REPLACE TABLE rpt.summary AS
SELECT (SELECT count(*) FROM mart.dim_artist)                                  AS artists,
       (SELECT count(*) FROM mart.dim_release)                                 AS releases,
       count(*)                                                                AS analysable_releases,
       round(median(uplift_ratio), 2)                                          AS median_uplift,
       round(100 * avg((uplift_ratio >= 1.25)::INT), 0)                        AS pct_meaningful_lift,
       round(median(half_life_day), 0)                                         AS median_half_life_days,
       (SELECT min(view_date) FROM mart.fact_daily_attention)                  AS data_from,
       (SELECT max(view_date) FROM mart.fact_daily_attention)                  AS data_to
FROM rpt.analysable;
