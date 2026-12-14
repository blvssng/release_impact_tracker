-- Staging: unnest the daily Wikipedia pageview array into one row per article per day.
CREATE OR REPLACE VIEW stg.pageviews AS
SELECT p.key AS wiki_title,
       CAST(strptime(json_extract_string(j.value, '$.timestamp'), '%Y%m%d%H') AS DATE) AS view_date,
       CAST(json_extract_string(j.value, '$.views') AS BIGINT) AS views
FROM raw.api_payload p, json_each(p.payload, '$.items') AS j
WHERE p.source = 'wikipedia' AND p.entity = 'pageviews';
