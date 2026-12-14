"""Match a seed name to the right Deezer artist (and refuse weak matches)."""
from ingestion import deezer

from .normalise import similarity

MIN_SCORE = 0.85


def pick_best(name, candidates, min_score=MIN_SCORE):
    """Highest name similarity wins; fan count breaks ties (so the real act beats a tribute act)."""
    scored = [(similarity(name, c.get("name", "")), c.get("nb_fan", 0), c) for c in candidates]
    scored = [s for s in scored if s[0] >= min_score]
    if not scored:
        return None, 0.0
    score, _, best = max(scored, key=lambda s: (s[0], s[1]))
    return best, score


def resolve_artist(client, name, min_score=MIN_SCORE):
    """Return (full Deezer artist payload, match score), or (None, 0.0) when nothing matches well enough."""
    best, score = pick_best(name, deezer.search_artists(client, name), min_score)
    if not best:
        return None, 0.0
    return deezer.get_artist(client, best["id"]), score
