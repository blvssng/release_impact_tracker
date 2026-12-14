-- Staging: parse the raw Deezer artist JSON into typed columns (schema-on-read).
CREATE OR REPLACE VIEW stg.artist AS
SELECT CAST(json_extract_string(p.payload, '$.id') AS BIGINT)        AS artist_id,
       json_extract_string(p.payload, '$.name')                      AS artist_name,
       CAST(json_extract_string(p.payload, '$.nb_fan') AS BIGINT)    AS nb_fan,
       CAST(json_extract_string(p.payload, '$.nb_album') AS INTEGER) AS nb_album,
       s.wiki_title,
       p.fetched_at
FROM raw.api_payload p
JOIN raw.seed_artist s ON s.name = p.key
WHERE p.source = 'deezer' AND p.entity = 'artist';
