"""Shared test helpers: a fake HTTP session and functions that land small raw payloads."""
from datetime import timedelta

from database import loader
from ingestion.http_client import Client


class FakeResponse:
    def __init__(self, status=200, data=None, headers=None):
        self.status_code, self._data, self.headers = status, data, headers or {}

    def json(self):
        return self._data


class Seq:
    """Several answers for one route, returned one per call (the last one repeats)."""
    def __init__(self, *items):
        self.items = list(items)

    def next(self):
        return self.items.pop(0) if len(self.items) > 1 else self.items[0]


class FakeSession:
    """Stands in for requests.Session. Routes by URL substring. A route answer is a payload, a FakeResponse or a Seq."""
    def __init__(self, routes):
        self.routes, self.calls, self.headers = routes, [], {}

    def get(self, url, params=None, timeout=None):
        self.calls.append((url, params))
        for needle, answer in self.routes:
            if needle in url:
                resp = answer.next() if isinstance(answer, Seq) else answer
                return resp if isinstance(resp, FakeResponse) else FakeResponse(200, resp)
        return FakeResponse(404, None)


def fake_client(routes):
    sleeps = []
    return Client(min_interval=0, session=FakeSession(routes), sleep=sleeps.append), sleeps


def land_series(con, wiki, start, values):
    items = [{"timestamp": f"{start + timedelta(days=i):%Y%m%d}00", "views": v} for i, v in enumerate(values)]
    loader.upsert_payload(con, "wikipedia", "pageviews", wiki, {"items": items})


def land_artist(con, name, wiki, artist_id=1, fans=1000):
    loader.upsert_payload(con, "deezer", "artist", name, {"id": artist_id, "name": name, "nb_fan": fans, "nb_album": 1})
    con.execute("INSERT OR REPLACE INTO raw.seed_artist VALUES (?, ?)", [name, wiki])


def land_album(con, album_id, artist_id, title, date, rtype="single", label="Island Records", tracks=1):
    loader.upsert_payload(con, "deezer", "album", album_id, {
        "id": album_id, "title": title, "label": label, "nb_tracks": tracks, "release_date": date,
        "record_type": rtype, "explicit_lyrics": False, "genres": {"data": [{"name": "Pop"}]},
        "artist": {"id": artist_id, "name": "x"}})
