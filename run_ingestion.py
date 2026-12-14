"""Live ingestion: resolve each seed artist, land its releases and daily pageviews as raw JSON."""
import logging
from datetime import date, timedelta

from database import loader
from matching.artist_resolver import resolve_artist
from matching.wikipedia_resolver import resolve_title

from . import config, deezer, wikipedia

log = logging.getLogger("ria.ingestion")


def months_ago(d, months):
    y, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    return date(y, m + 1, min(d.day, 28))


def run_live(con, client, today=None, run_id="live", seeds=None):
    today = today or date.today()
    seeds = seeds or config.SEED_ARTISTS
    rel_start = months_ago(today, config.LOOKBACK_MONTHS)
    pv_start = rel_start - timedelta(days=config.BASELINE_DAYS)
    pv_end = today - timedelta(days=2)               # Wikimedia publishes with a short lag
    loader.reset_raw(con)
    loader.seed_reference_tables(con, seeds)
    for name, preferred_title in seeds:
        artist, score = resolve_artist(client, name)
        if not artist:
            log.warning("no confident Deezer match for %s", name)
            continue
        loader.upsert_payload(con, "deezer", "artist", name, artist, {"q": name, "match_score": round(score, 3)}, run_id=run_id)
        stubs = [a for a in deezer.list_albums(client, artist["id"])
                 if (a.get("release_date") or "") >= rel_start.isoformat() and a.get("record_type") in config.RELEASE_TYPES]
        for stub in stubs:
            if loader.have(con, "deezer", "album", stub["id"]):
                continue                              # incremental: skip what is already landed
            album = deezer.get_album(client, stub["id"])
            if album:
                loader.upsert_payload(con, "deezer", "album", stub["id"], album, run_id=run_id)
        title = resolve_title(client, name, preferred_title)
        if title != preferred_title:
            log.info("wikipedia title for %s: %s -> %s", name, preferred_title, title)
            loader.update_wiki_title(con, name, title)
        status, pv = wikipedia.fetch_pageviews(client, title, pv_start, pv_end)
        if pv:
            loader.upsert_payload(con, "wikipedia", "pageviews", title, pv, {"start": str(pv_start), "end": str(pv_end)}, run_id=run_id)
        else:
            log.warning("no pageviews for article %s (status %s)", title, status)
        log.info("loaded %s: %d releases in window", name, len(stubs))
