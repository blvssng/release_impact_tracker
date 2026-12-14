-- Mart: one row per artist (latest snapshot of the fan count).
CREATE OR REPLACE TABLE mart.dim_artist AS
SELECT artist_id, artist_name, wiki_title, nb_fan, nb_album
FROM stg.artist
QUALIFY row_number() OVER (PARTITION BY artist_id ORDER BY fetched_at DESC) = 1;
