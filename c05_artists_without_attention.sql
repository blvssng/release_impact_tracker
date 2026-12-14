-- name: Seed artists with no pageview data (wrong article title, or no article)
-- severity: warn
SELECT s.name, s.wiki_title FROM raw.seed_artist s
WHERE NOT EXISTS (SELECT 1 FROM stg.pageviews v WHERE v.wiki_title = s.wiki_title);
