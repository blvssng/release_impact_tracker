-- Mart: one row per distinct release, with label group and release cadence.
CREATE OR REPLACE TABLE mart.dim_release AS
WITH dedup AS (                       -- Deezer lists editions of the same release separately
    SELECT * FROM stg.release
    WHERE release_date IS NOT NULL AND record_type IN ('single', 'ep', 'album')
    QUALIFY row_number() OVER (PARTITION BY artist_id, lower(title), release_date
                               ORDER BY nb_tracks DESC, release_id) = 1
), labelled AS (
    SELECT d.release_id, m.group_name
    FROM dedup d JOIN ref.label_group m ON regexp_matches(lower(d.label), m.pattern)
    QUALIFY row_number() OVER (PARTITION BY d.release_id ORDER BY m.priority) = 1
)
SELECT d.release_id, d.artist_id, d.title, d.release_date, d.record_type, d.label,
       COALESCE(l.group_name, CASE WHEN d.label IS NULL THEN 'Unknown' ELSE 'Other label' END) AS label_group,
       d.nb_tracks, d.is_explicit, d.genre,
       dayname(d.release_date) AS release_day,
       d.release_date - LAG(d.release_date) OVER w AS days_since_prev_release,
       COUNT(*) OVER (PARTITION BY d.artist_id ORDER BY d.release_date
                      RANGE BETWEEN INTERVAL 60 DAYS PRECEDING AND INTERVAL 1 DAY PRECEDING) AS releases_prev_60d
FROM dedup d LEFT JOIN labelled l USING (release_id)
WINDOW w AS (PARTITION BY d.artist_id ORDER BY d.release_date);
