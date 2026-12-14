-- Q: How do IslandEMI releases compare with other labels in the sample?
CREATE OR REPLACE TABLE rpt.uplift_by_label AS
SELECT label_group AS segment, count(*) AS n_releases,
       round(median(uplift_ratio), 2)               AS median_uplift,
       round(quantile_cont(uplift_ratio, 0.25), 2)  AS p25_uplift,
       round(quantile_cont(uplift_ratio, 0.75), 2)  AS p75_uplift,
       round(median(incremental_views_28d))         AS median_incremental_views,
       round(100 * avg((uplift_ratio >= 1.25)::INT)) AS pct_meaningful_lift,
       count(*) < 5                                 AS low_sample
FROM rpt.analysable GROUP BY 1 ORDER BY median_uplift DESC;
