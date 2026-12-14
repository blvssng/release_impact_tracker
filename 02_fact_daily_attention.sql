-- Mart: daily attention (Wikipedia pageviews) per artist. Grain: artist x day.
CREATE OR REPLACE TABLE mart.fact_daily_attention AS
SELECT a.artist_id, v.view_date, v.views
FROM stg.pageviews v
JOIN mart.dim_artist a USING (wiki_title)
QUALIFY row_number() OVER (PARTITION BY a.artist_id, v.view_date ORDER BY v.views DESC) = 1;
