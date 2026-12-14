-- Q: Is a label difference real, or just a different mix of release types?
-- Comparing labels within each release type removes the mix effect.
CREATE OR REPLACE TABLE rpt.label_by_type AS
SELECT label_group, record_type, count(*) AS n_releases,
       round(median(uplift_ratio), 2) AS median_uplift
FROM rpt.analysable GROUP BY 1, 2 ORDER BY 2, 1;
