from datetime import date

from database import loader, runner
from ingestion import deezer, run_ingestion, wikipedia
from tests.helpers import Seq, fake_client


def test_list_albums_follows_pagination():
    c, _ = fake_client([("/artist/7/albums", Seq({"data": [{"id": 1}], "next": "https://api.deezer.com/artist/7/albums?index=1"}, {"data": [{"id": 2}]}))])
    assert [a["id"] for a in deezer.list_albums(c, 7)] == [1, 2]


def test_pageview_url_uses_compact_dates():
    c, _ = fake_client([("pageviews", {"items": []})])
    wikipedia.fetch_pageviews(c, "Jungle_(band)", date(2026, 1, 5), date(2026, 2, 9))
    assert c.session.calls[0][0].endswith("/Jungle_(band)/daily/20260105/20260209")


def test_search_titles_pairs_titles_with_descriptions():
    c, _ = fake_client([("w/api.php", ["Q", ["A", "B"], ["desc a", "desc b"], ["u1", "u2"]])])
    assert wikipedia.search_titles(c, "Q") == [("A", "desc a"), ("B", "desc b")]


def test_live_run_lands_payloads_that_the_staging_sql_can_read(con):
    items = [{"timestamp": f"202601{d:02d}00", "views": 100 + d} for d in range(1, 29)]
    c, _ = fake_client([
        ("/search/artist", {"data": [{"id": 42, "name": "Test Act", "nb_fan": 1234}]}),
        ("/artist/42/albums", {"data": [
            {"id": 900, "release_date": "2026-01-16", "record_type": "single"},
            {"id": 901, "release_date": "2010-01-01", "record_type": "album"},        # too old: skipped
            {"id": 902, "release_date": "2026-01-02", "record_type": "compile"}]}),   # excluded type
        ("/artist/42", {"id": 42, "name": "Test Act", "nb_fan": 1234, "nb_album": 3}),
        ("/album/900", {"id": 900, "title": "Song", "label": "Island Records", "nb_tracks": 1, "release_date": "2026-01-16",
                        "record_type": "single", "explicit_lyrics": False, "genres": {"data": [{"name": "Pop"}]}, "artist": {"id": 42}}),
        ("/page/summary/Test_Act", {"type": "standard", "description": "English singer"}),
        ("pageviews", {"items": items}),
    ])
    run_ingestion.run_live(con, c, today=date(2026, 2, 20), seeds=[("Test Act", "Test_Act")])
    runner.build_models(con)
    assert con.execute("SELECT count(*) FROM stg.release").fetchone()[0] == 1
    assert con.execute("SELECT count(*) FROM stg.pageviews").fetchone()[0] == 28
    assert con.execute("SELECT artist_id, nb_fan, wiki_title FROM stg.artist").fetchone() == (42, 1234, "Test_Act")


def test_live_run_replaces_a_wrong_wikipedia_title_and_skips_unknown_artists(con):
    c, _ = fake_client([
        ("/search/artist", {"data": [{"id": 5, "name": "Wet Leg", "nb_fan": 9}]}),
        ("/artist/5/albums", {"data": []}),
        ("/artist/5", {"id": 5, "name": "Wet Leg", "nb_fan": 9, "nb_album": 1}),
        ("/page/summary/Wrong_Title", {"type": "disambiguation", "description": "may refer to"}),
        ("w/api.php", ["Wet Leg", ["Wet Leg", "Wet Leg (album)"], ["English indie rock band", "2022 album"], ["u1", "u2"]]),
        ("Wet_Leg/daily", {"items": [{"timestamp": "2026010100", "views": 10}]}),
    ])
    run_ingestion.run_live(con, c, today=date(2026, 2, 20), seeds=[("Wet Leg", "Wrong_Title"), ("Nobody Real", "Nobody")])
    assert con.execute("SELECT wiki_title FROM raw.seed_artist WHERE name = 'Wet Leg'").fetchone()[0] == "Wet_Leg"
    assert con.execute("SELECT count(*) FROM raw.api_payload WHERE entity = 'artist'").fetchone()[0] == 1   # unknown artist skipped
