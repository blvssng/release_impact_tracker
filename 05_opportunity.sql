-- Q: Where is attention ahead of the fan base? (candidates for audience growth work)
CREATE OR REPLACE TABLE rpt.opportunity AS
WITH recent AS (
    SELECT artist_id, avg(views) AS avg_daily_views_90d
    FROM mart.fact_daily_attention
    WHERE view_date > (SELECT max(view_date) FROM mart.fact_daily_attention) - 90
    GROUP BY 1
), joined AS (
    SELECT a.artist_id, a.artist_name, a.nb_fan,
           round(r.avg_daily_views_90d) AS avg_daily_views_90d,
           round(r.avg_daily_views_90d / (a.nb_fan / 1000.0), 2) AS views_per_1k_fans
    FROM mart.dim_artist a JOIN recent r USING (artist_id) WHERE a.nb_fan > 0
), flagged AS (
    SELECT *, avg_daily_views_90d >= (SELECT median(avg_daily_views_90d) FROM joined) AS high_attention,
              nb_fan <= (SELECT median(nb_fan) FROM joined) AS small_fan_base
    FROM joined
)
SELECT f.artist_id, f.artist_name, f.nb_fan, f.avg_daily_views_90d, f.views_per_1k_fans, s.segment
FROM flagged f
JOIN ref.opportunity_segment s ON s.high_attention = f.high_attention AND s.small_fan_base = f.small_fan_base
ORDER BY f.views_per_1k_fans DESC;
