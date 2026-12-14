import pytest

from matching.artist_resolver import pick_best, resolve_artist
from matching.normalise import normalise_name, similarity
from matching.wikipedia_resolver import resolve_title, score_title
from tests.helpers import fake_client


@pytest.mark.parametrize("raw,clean", [("Florence + The Machine", "florence and the machine"), ("The Killers", "killers"),
                                       ("Mumford & Sons", "mumford and sons"), ("Björk", "bjork"), ("Fred again..", "fred again"),
                                       ("Rag'n'Bone Man", "rag n bone man"), ("  RAYE ", "raye")])
def test_normalise_name(raw, clean):
    assert normalise_name(raw) == clean


def test_similarity_is_one_for_equivalent_names_and_low_for_different_ones():
    assert similarity("The Killers", "killers") == 1.0
    assert similarity("Jungle", "Jungle Tribute Band") < 0.85
    assert similarity("Beyonce", "Beyoncé") == 1.0


def test_pick_best_prefers_the_real_act_over_a_tribute_act_and_breaks_ties_by_fans():
    cands = [{"id": 1, "name": "Jungle Tribute Band", "nb_fan": 999999}, {"id": 2, "name": "Jungle", "nb_fan": 10},
             {"id": 3, "name": "JUNGLE", "nb_fan": 500}]
    best, score = pick_best("Jungle", cands)
    assert best["id"] == 3 and score == 1.0


def test_pick_best_refuses_weak_matches():
    assert pick_best("Sam Fender", [{"id": 1, "name": "Samantha Fox", "nb_fan": 5}]) == (None, 0.0)


def test_resolve_artist_returns_full_payload_and_none_when_unknown():
    c, _ = fake_client([("/search/artist", {"data": [{"id": 3, "name": "JUNGLE", "nb_fan": 500}]}), ("/artist/3", {"id": 3, "name": "JUNGLE", "nb_fan": 500})])
    artist, score = resolve_artist(c, "Jungle")
    assert artist["id"] == 3 and score == 1.0
    c2, _ = fake_client([("/search/artist", {"data": []})])
    assert resolve_artist(c2, "Nobody") == (None, 0.0)


def test_title_score_rewards_music_evidence():
    assert score_title("Jungle", "Jungle (band)", "British band") > score_title("Jungle", "Jungle", "1990s film")


def test_resolve_title_keeps_a_valid_preferred_title():
    c, _ = fake_client([("/page/summary/Jungle_(band)", {"type": "standard", "description": "British band"})])
    assert resolve_title(c, "Jungle", "Jungle_(band)") == "Jungle_(band)"


def test_resolve_title_falls_back_to_search_when_preferred_is_a_disambiguation_page():
    c, _ = fake_client([("/page/summary/Jungle", {"type": "disambiguation", "description": "may refer to"}),
                        ("w/api.php", ["Jungle", ["Jungle", "Jungle (band)"], ["tropical forest", "British band"], ["u", "u"]])])
    assert resolve_title(c, "Jungle", "Jungle") == "Jungle_(band)"


def test_resolve_title_keeps_preferred_when_search_finds_nothing_convincing():
    c, _ = fake_client([("/page/summary/Odd", None), ("w/api.php", ["Odd", ["Odd job"], ["a chore"], ["u"]])])
    assert resolve_title(c, "Odd", "Odd") == "Odd"
