"""Find the right English Wikipedia article for an artist: check the preferred title, else search."""
import re

from ingestion import wikipedia

from .normalise import similarity

MUSIC_WORDS = ("singer", "musician", "band", "rapper", "songwriter", "record producer", "dj", "duo", "group", "vocalist")
MIN_SCORE = 0.8


def looks_like_music_page(description):
    return any(w in (description or "").lower() for w in MUSIC_WORDS)


def score_title(name, title, description):
    base = re.sub(r"\s*\(.*?\)\s*$", "", title.replace("_", " "))       # "Jungle (band)" -> "Jungle"
    bonus = 0.25 if looks_like_music_page(description) or re.search(r"\((band|singer|musician|rapper)", title) else 0.0
    return min(similarity(name, base) + bonus, 1.25)


def resolve_title(client, name, preferred=None):
    """Keep the preferred title when it is a real music article; otherwise take the best search hit."""
    if preferred:
        summary = wikipedia.page_summary(client, preferred)
        if summary and summary.get("type") == "standard" and looks_like_music_page(summary.get("description")):
            return preferred
    hits = [(score_title(name, t, d), t) for t, d in wikipedia.search_titles(client, name)]
    hits = [h for h in hits if h[0] >= MIN_SCORE + 0.25]            # needs a name match AND evidence it is about music
    return max(hits)[1].replace(" ", "_") if hits else preferred
