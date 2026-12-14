-- Q: Does releasing again soon after a previous release dampen or boost the next one?
-- Segment names come from ref.cadence_segment (defined once in classification/segments.py).
CREATE OR REPLACE TABLE rpt.uplift_by_cadence AS
SELECT c.segment, count(*) AS n_releases,
       round(median(a.uplift_ratio), 2)               AS median_uplift,
       round(quantile_cont(a.uplift_ratio, 0.25), 2)  AS p25_uplift,
       round(quantile_cont(a.uplift_ratio, 0.75), 2)  AS p75_uplift,
       round(median(a.incremental_views_28d))         AS median_incremental_views,
       round(100 * avg((a.uplift_ratio >= 1.25)::INT)) AS pct_meaningful_lift,
       count(*) < 5                                   AS low_sample
FROM rpt.analysable a
JOIN ref.cadence_segment c ON a.releases_prev_60d BETWEEN c.min_prior AND c.max_prior
GROUP BY 1 ORDER BY min(c.min_prior);
