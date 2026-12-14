-- Recurring report: last 28 days against the 28 days before, anchored on the latest data date.
CREATE OR REPLACE TABLE rpt.weekly_momentum AS
WITH anchor AS (SELECT max(view_date) AS d FROM mart.fact_daily_attention),
agg AS (
    SELECT f.artist_id,
           sum(views) FILTER (WHERE view_date > d - 28)                       AS last_28d,
           sum(views) FILTER (WHERE view_date <= d - 28 AND view_date > d - 56) AS prior_28d,
           count(*)   FILTER (WHERE view_date > d - 56)                       AS days_covered
    FROM mart.fact_daily_attention f, anchor GROUP BY f.artist_id
)
SELECT a.artist_id, n.artist_name, a.last_28d, a.prior_28d,
       round(100.0 * (a.last_28d - a.prior_28d) / a.prior_28d, 1) AS momentum_pct
FROM agg a JOIN mart.dim_artist n USING (artist_id)
WHERE a.prior_28d > 0 AND a.days_covered >= 50 ORDER BY momentum_pct DESC;

CREATE OR REPLACE TABLE rpt.weekly_series AS
WITH anchor AS (SELECT max(view_date) AS d FROM mart.fact_daily_attention)
SELECT f.artist_id, 7 - CAST(floor((d - f.view_date) / 7.0) AS INTEGER) AS week_idx, sum(views) AS views
FROM mart.fact_daily_attention f, anchor
WHERE f.view_date > d - 56 GROUP BY 1, 2;
