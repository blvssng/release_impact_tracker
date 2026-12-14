"""Name normalisation and similarity, used to match the same artist across different sources."""
import re
import unicodedata
from difflib import SequenceMatcher


def normalise_name(text):
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    text = text.replace("&", " and ").replace("+", " and ")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    text = re.sub(r"^the\s+", "", " ".join(text.split()))
    return text


def similarity(a, b):
    """0 to 1. Exactly 1.0 when the two names are the same after normalisation."""
    na, nb = normalise_name(a), normalise_name(b)
    return 1.0 if na and na == nb else SequenceMatcher(None, na, nb).ratio()
