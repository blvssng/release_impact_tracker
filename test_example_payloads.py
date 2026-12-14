"""Contract test: the example payloads in examples/api_responses must be readable by the staging SQL."""
import json
from pathlib import Path

from database import loader, runner

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "api_responses"


def load_json(name):
    return json.loads((EXAMPLES / name).read_text())


def test_example_payloads_parse_through_the_staging_views(con):
    loader.seed_reference_tables(con, [("Example Artist", "Example_Artist")])
    loader.upsert_payload(con, "deezer", "artist", "Example Artist", load_json("deezer_artist.json"))
    loader.upsert_payload(con, "deezer", "album", 5000001, load_json("deezer_album.json"))
    loader.upsert_payload(con, "wikipedia", "pageviews", "Example_Artist", load_json("wikipedia_pageviews.json"))
    runner.build_models(con)
    assert con.execute("SELECT artist_id, artist_name, nb_fan, wiki_title FROM stg.artist").fetchone() == (9000001, "Example Artist", 480213, "Example_Artist")
    rel = con.execute("SELECT release_id, artist_id, record_type, label, nb_tracks, genre, CAST(release_date AS VARCHAR) FROM stg.release").fetchone()
    assert rel == (5000001, 9000001, "single", "Island Records", 1, "Pop", "2026-01-16")
    assert con.execute("SELECT count(*), sum(views) FROM stg.pageviews").fetchone() == (3, 812 + 790 + 845)
