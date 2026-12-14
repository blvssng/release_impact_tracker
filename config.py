"""Ingestion settings. Edit this file to change artists, windows or endpoints."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Wikimedia and Deezer ask API callers to identify themselves.
# Set RIA_CONTACT to an email or your GitHub URL before running in live mode.
USER_AGENT = ("release-impact-analytics/1.0 (portfolio project; contact: "
              + os.getenv("RIA_CONTACT", "set-RIA_CONTACT-env-var") + ")")

DEEZER = "https://api.deezer.com"
WIKI_PAGEVIEWS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user"
WIKI_SEARCH = "https://en.wikipedia.org/w/api.php"
WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary"

LOOKBACK_MONTHS = 18   # releases newer than this are analysed
BASELINE_DAYS = 28     # days before release used as the baseline
POST_DAYS = 28         # days after release that are measured
RELEASE_TYPES = ("single", "ep", "album")   # compilations are excluded on purpose

# (name searched on Deezer, preferred English Wikipedia article title).
# Seeds are a mix of labels so labels can be compared. The label comes from the API, never from here.
# The matching package checks each preferred title and falls back to a search if it is wrong.
SEED_ARTISTS = [
    ("Sam Fender", "Sam_Fender"), ("Lewis Capaldi", "Lewis_Capaldi"),
    ("RAYE", "Raye_(singer)"), ("Dua Lipa", "Dua_Lipa"), ("Ed Sheeran", "Ed_Sheeran"),
    ("Stormzy", "Stormzy"), ("Central Cee", "Central_Cee"),
    ("Florence + The Machine", "Florence_and_the_Machine"),
    ("Mumford & Sons", "Mumford_%26_Sons"), ("The Killers", "The_Killers"),
    ("Ellie Goulding", "Ellie_Goulding"), ("Calvin Harris", "Calvin_Harris"),
    ("Jungle", "Jungle_(band)"), ("Arlo Parks", "Arlo_Parks"),
    ("Little Simz", "Little_Simz"), ("Wolf Alice", "Wolf_Alice"),
    ("Declan McKenna", "Declan_McKenna"), ("Rag'n'Bone Man", "Rag%27n%27Bone_Man"),
    ("Anne-Marie", "Anne-Marie"), ("Wet Leg", "Wet_Leg"),
    ("Fred again..", "Fred_Again.."), ("Jorja Smith", "Jorja_Smith"),
    ("Years & Years", "Years_%26_Years"), ("Self Esteem", "Self_Esteem_(musician)"),
]
