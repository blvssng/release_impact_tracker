"""Build ArtistProfile objects from the mart and report tables."""
from dashboard_data import rows

from .profile import ArtistProfile, ReleaseSummary


def build_profiles(con):
    """Return {artist_id: ArtistProfile} for every artist in mart.dim_artist."""
    profiles = {}
    for r in rows(con, """
            SELECT a.artist_id, a.artist_name, a.nb_fan, o.avg_daily_views_90d, o.views_per_1k_fans, o.segment, m.momentum_pct
            FROM mart.dim_artist a
            LEFT JOIN rpt.opportunity o USING (artist_id)
            LEFT JOIN rpt.weekly_momentum m USING (artist_id)
            ORDER BY a.artist_name"""):
        profiles[r["artist_id"]] = ArtistProfile(r["artist_id"], r["artist_name"], r["nb_fan"], r["avg_daily_views_90d"],
                                                 r["views_per_1k_fans"], r["segment"], r["momentum_pct"])
    for r in rows(con, """
            SELECT d.artist_id, d.title, d.release_date, d.record_type, d.label_group, w.uplift_ratio,
                   COALESCE(w.has_usable_window AND w.is_clean_window, FALSE) AS analysable
            FROM mart.dim_release d JOIN mart.fact_release_window w USING (release_id)
            ORDER BY d.release_date"""):
        if r["artist_id"] in profiles:
            profiles[r["artist_id"]].releases.append(ReleaseSummary(
                r["title"], r["release_date"], r["record_type"], r["label_group"], r["uplift_ratio"], r["analysable"]))
    return profiles
