-- Data coverage, shown in the dashboard so readers can judge how much to trust the numbers.
CREATE OR REPLACE TABLE rpt.coverage AS
SELECT 1 AS ord, 'Seed artists' AS metric, (SELECT count(*) FROM raw.seed_artist) AS value
UNION ALL SELECT 2, 'Artists found on Deezer', (SELECT count(*) FROM mart.dim_artist)
UNION ALL SELECT 3, 'Artists with pageview data', (SELECT count(DISTINCT artist_id) FROM mart.fact_daily_attention)
UNION ALL SELECT 4, 'Releases in scope (single, EP, album)', (SELECT count(*) FROM mart.dim_release)
UNION ALL SELECT 5, 'Releases with a label', (SELECT count(*) FROM mart.dim_release WHERE label IS NOT NULL)
UNION ALL SELECT 6, 'Releases with a usable 28-day baseline', (SELECT count(*) FROM mart.fact_release_window WHERE has_usable_window)
UNION ALL SELECT 7, 'Releases analysed (usable and no other release within 7 days)', (SELECT count(*) FROM rpt.analysable);
