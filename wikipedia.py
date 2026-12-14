"""Wikimedia APIs: daily pageviews, article search and page summaries (no key needed)."""
from . import config


def fetch_pageviews(client, article, start, end):
    url = f"{config.WIKI_PAGEVIEWS}/{article}/daily/{start:%Y%m%d}/{end:%Y%m%d}"
    return client.get_json(url)


def search_titles(client, name, limit=8):
    """Return [(title, description)] from Wikipedia's opensearch endpoint."""
    _, data = client.get_json(config.WIKI_SEARCH, {"action": "opensearch", "search": name, "limit": limit,
                                                   "namespace": 0, "format": "json"})
    if not data or len(data) < 3:
        return []
    return list(zip(data[1], data[2]))


def page_summary(client, title):
    _, data = client.get_json(f"{config.WIKI_SUMMARY}/{title}")
    return data
