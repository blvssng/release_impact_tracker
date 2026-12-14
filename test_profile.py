from artist_profile.builder import build_profiles
from artist_profile.profile import ArtistProfile, ReleaseSummary
from datetime import date


def rel(uplift, analysable=True):
    return ReleaseSummary("T", date(2026, 1, 1), "single", "IslandEMI", uplift, analysable)


def test_median_uplift_ignores_releases_that_were_not_analysed():
    p = ArtistProfile(1, "A", releases=[rel(1.2), rel(1.8), rel(9.9, analysable=False), rel(None)])
    assert len(p.analysed) == 2 and p.median_uplift == 1.5


def test_summary_is_plain_language_and_handles_missing_data():
    full = ArtistProfile(1, "Demo", 120000, 74.0, 0.62, "Growth opportunity", 12.4, [rel(1.5)])
    text = full.summary()
    assert "120,000 Deezer fans" in text and "Growth opportunity" in text and "1.50x" in text and "+12%" in text
    bare = ArtistProfile(2, "Quiet").summary()
    assert "not enough attention data" in bare and "No release has a usable measurement window" in bare


def test_profiles_are_built_for_every_artist_in_the_warehouse(demo_con):
    profiles = build_profiles(demo_con)
    assert len(profiles) == demo_con.execute("SELECT count(*) FROM mart.dim_artist").fetchone()[0]
    assert sum(len(p.releases) for p in profiles.values()) == demo_con.execute("SELECT count(*) FROM mart.dim_release").fetchone()[0]
    assert any(p.analysed for p in profiles.values())
