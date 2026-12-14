-- Staging: one row per Deezer album object (singles, EPs, albums, compilations).
CREATE OR REPLACE VIEW stg.release AS
SELECT CAST(json_extract_string(payload, '$.id') AS BIGINT)            AS release_id,
       CAST(json_extract_string(payload, '$.artist.id') AS BIGINT)     AS artist_id,
       json_extract_string(payload, '$.title')                         AS title,
       TRY_CAST(json_extract_string(payload, '$.release_date') AS DATE) AS release_date,
       lower(json_extract_string(payload, '$.record_type'))            AS record_type,
       NULLIF(trim(json_extract_string(payload, '$.label')), '')       AS label,
       CAST(json_extract_string(payload, '$.nb_tracks') AS INTEGER)    AS nb_tracks,
       COALESCE(json_extract_string(payload, '$.explicit_lyrics'), 'false') = 'true' AS is_explicit,
       json_extract_string(payload, '$.genres.data[0].name')           AS genre,
       fetched_at
FROM raw.api_payload
WHERE source = 'deezer' AND entity = 'album';
