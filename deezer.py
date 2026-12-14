"""Thin wrappers around the Deezer public API (no key needed)."""
from . import config


def search_artists(client, name, limit=10):
    _, data = client.get_json(f"{config.DEEZER}/search/artist", {"q": name, "limit": limit})
    return (data or {}).get("data", [])


def get_artist(client, artist_id):
    _, data = client.get_json(f"{config.DEEZER}/artist/{artist_id}")
    return data


def list_albums(client, artist_id):
    """Follow Deezer pagination to collect every album stub for an artist."""
    url, params, out = f"{config.DEEZER}/artist/{artist_id}/albums", {"limit": 100}, []
    while url:
        _, data = client.get_json(url, params)
        if not data:
            break
        out.extend(data.get("data", []))
        url, params = data.get("next"), None
    return out


def get_album(client, album_id):
    _, data = client.get_json(f"{config.DEEZER}/album/{album_id}")
    return data
