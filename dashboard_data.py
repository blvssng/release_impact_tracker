"""Query layer for every dashboard. Plain Python (lists of dicts), so it works without pandas
and can be unit tested directly. Both app.py and scripts/build_static_dashboard.py use it."""


def rows(con, sql, params=None):
    cur = con.execute(sql, params or [])
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def run_info(con):
    """Latest run: its mode (demo or live), timing and status."""
    found = rows(con, "SELECT mode, started_at, finished_at, status FROM raw.ingestion_log ORDER BY started_at DESC LIMIT 1")
    return found[0] if found else {"mode": "unknown", "started_at": None, "finished_at": None, "status": "none"}


def mode_label(mode):
    return {"demo": "DEMO (synthetic data)", "live": "LIVE (Deezer + Wikimedia)"}.get(mode, "UNKNOWN DATA SOURCE")


def load_dashboard_data(con):
    d = {
        "run": run_info(con),
        "summary": rows(con, "SELECT * FROM rpt.summary")[0],
        "uplift_by_type": rows(con, "SELECT * FROM rpt.uplift_by_type"),
        "uplift_by_label": rows(con, "SELECT * FROM rpt.uplift_by_label"),
        "uplift_by_cadence": rows(con, "SELECT * FROM rpt.uplift_by_cadence"),
        "label_by_type": rows(con, "SELECT * FROM rpt.label_by_type"),
        "opportunity": rows(con, "SELECT * FROM rpt.opportunity"),
        "momentum": rows(con, "SELECT * FROM rpt.weekly_momentum"),
        "weekly_series": rows(con, "SELECT artist_id, week_idx, views FROM rpt.weekly_series ORDER BY artist_id, week_idx"),
        "coverage": rows(con, "SELECT * FROM rpt.coverage ORDER BY ord"),
        "checks": rows(con, "SELECT * FROM rpt.check_results"),
        "artists": rows(con, "SELECT DISTINCT artist_id, artist_name FROM rpt.timeline ORDER BY artist_name"),
        "timeline": rows(con, "SELECT artist_id, view_date, views FROM rpt.timeline ORDER BY artist_id, view_date"),
        "markers": rows(con, "SELECT * FROM rpt.release_markers ORDER BY release_date"),
    }
    d["mode_label"] = mode_label(d["run"]["mode"])
    return d


def series_for(data, artist_id):
    return [(r["view_date"], r["views"]) for r in data["timeline"] if r["artist_id"] == artist_id]


def markers_for(data, artist_id):
    return [m for m in data["markers"] if m["artist_id"] == artist_id]
