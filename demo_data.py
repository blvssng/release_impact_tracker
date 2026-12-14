"""Offline demo data (examples/demo_data.py). SYNTHETIC: fictional artists, invented numbers, never real results.

It has the same JSON shape as the live APIs, so every later stage (staging SQL, marts,
checks, analysis, dashboard) runs unchanged. Effects are planted on purpose (albums lift
attention more than EPs, and EPs more than singles; labels have NO effect) so the tests
can confirm the SQL recovers them.
"""
import math
import random
from datetime import date, timedelta

from database import loader

DEMO_TODAY = date(2026, 3, 31)
AMPLITUDE = {"album": 2.2, "ep": 1.6, "single": 1.35}      # planted effect sizes
LABELS = ["Island Records", "EMI Records", "Polydor Records", "Virgin Music", "Independent Records", "Self-released"]
GENRES = ["Pop", "Rock", "Hip Hop", "Electronic", "R&B"]
DOW = [1.04, 1.03, 1.00, 0.99, 1.00, 0.94, 0.96]


def _friday_on_or_after(d):
    return d + timedelta(days=(4 - d.weekday()) % 7)


def populate(con, seed=42, today=DEMO_TODAY, n_artists=14):
    rng = random.Random(seed)
    loader.reset_raw(con)
    start = today - timedelta(days=548 + 30)
    end = today - timedelta(days=2)
    seeds, album_id = [], 5_000_000
    for i in range(n_artists):
        letter = chr(65 + i)
        name, wiki, artist_id = f"Demo Artist {letter}", f"Demo_Artist_{letter}", 9_000_000 + i
        seeds.append((name, wiki))
        fans = int(10 ** rng.uniform(3.7, 6.7))
        loader.upsert_payload(con, "deezer", "artist", name,
                            {"id": artist_id, "name": name, "nb_fan": fans, "nb_album": 4, "type": "artist"}, run_id="demo")
        primary_label = rng.choice(LABELS)
        # --- releases: mostly Fridays; sometimes two close together to exercise the overlap filter
        releases, cursor = [], today - timedelta(days=520)
        for _ in range(rng.randint(3, 6)):
            gap = rng.choice([3, 5]) if (releases and rng.random() < 0.2) else rng.randint(25, 110)
            cursor = _friday_on_or_after(cursor + timedelta(days=gap))
            if cursor > today - timedelta(days=45):
                break
            rtype = rng.choices(["single", "ep", "album"], [0.5, 0.2, 0.3])[0]
            releases.append((cursor, rtype))
        # --- attention series
        base = 30 * (fans / 1e4) ** 0.45
        walk, series = 0.0, {}
        d = start
        while d <= end:
            walk = max(-0.5, min(0.5, walk + rng.gauss(0, 0.012)))
            level = base * math.exp(walk) * DOW[d.weekday()]
            for rdate, rtype in releases:
                t = (d - rdate).days
                if t >= 0:
                    level *= 1 + (AMPLITUDE[rtype] - 1) * math.exp(-t / 5)
            series[d] = max(1, int(level * math.exp(rng.gauss(0, 0.12))))
            d += timedelta(days=1)
        if letter == "M":                                    # planted data gap
            for k in range(200, 206):
                series.pop(start + timedelta(days=k), None)
        if letter != "N":                                    # N has no article at all
            items = [{"project": "en.wikipedia", "article": wiki, "granularity": "daily",
                      "timestamp": f"{day:%Y%m%d}00", "access": "all-access", "agent": "user", "views": v}
                     for day, v in series.items()]
            loader.upsert_payload(con, "wikipedia", "pageviews", wiki, {"items": items}, run_id="demo")
        # --- album objects
        for n, (rdate, rtype) in enumerate(releases):
            label = primary_label if rng.random() < 0.8 else rng.choice(LABELS)
            tracks = {"single": rng.randint(1, 3), "ep": rng.randint(4, 6), "album": rng.randint(9, 16)}[rtype]
            payload = {"id": album_id, "title": f"Demo Release {letter}{n + 1}", "label": label,
                       "nb_tracks": tracks, "duration": tracks * 200, "fans": rng.randint(10, 5000),
                       "release_date": rdate.isoformat(), "record_type": rtype,
                       "explicit_lyrics": rng.random() < 0.3,
                       "genres": {"data": [{"id": 1, "name": rng.choice(GENRES)}]},
                       "artist": {"id": artist_id, "name": name}}
            loader.upsert_payload(con, "deezer", "album", album_id, payload, run_id="demo")
            album_id += 1
            if rtype == "album" and rng.random() < 0.3:     # a deluxe edition that must be de-duplicated
                dup = dict(payload, id=album_id, nb_tracks=tracks + 4)
                loader.upsert_payload(con, "deezer", "album", album_id, dup, run_id="demo")
                album_id += 1
    loader.seed_reference_tables(con, seeds)
    return seeds
