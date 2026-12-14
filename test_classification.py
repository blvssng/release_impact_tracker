import pytest

from classification.label_groups import classify_label
from classification.segments import MEANINGFUL_LIFT, cadence_segment, opportunity_segment


@pytest.mark.parametrize("label,group", [("Island Records", "IslandEMI"), ("EMI Records", "IslandEMI"), ("Polydor Records", "Other UMG"),
                                         ("Virgin Music", "Other UMG"), ("Indie Co", "Other label"), (None, "Unknown"), ("  ", "Unknown"),
                                         ("Semi-Detached Records", "Other label")])      # "emi" inside a word must not match
def test_classify_label(label, group):
    assert classify_label(label) == group


def test_island_wins_over_other_umg_when_both_match():
    assert classify_label("Island / Universal Music") == "IslandEMI"


@pytest.mark.parametrize("n,expected", [(0, "Standalone"), (1, "Follow-up"), (2, "Busy campaign"), (7, "Busy campaign")])
def test_cadence_segment(n, expected):
    assert cadence_segment(n).startswith(expected)


@pytest.mark.parametrize("high,small,expected", [(True, True, "Growth opportunity"), (True, False, "Established"),
                                                 (False, True, "Early stage"), (False, False, "Re-engage fans")])
def test_opportunity_segment(high, small, expected):
    assert opportunity_segment(high, small) == expected


def test_meaningful_lift_threshold_is_25_percent():
    assert MEANINGFUL_LIFT == 1.25


def test_python_rules_agree_with_the_sql_models(demo_con):
    """The same definitions are loaded into ref.* tables, so SQL results must match the Python helpers."""
    for label, group in demo_con.execute("SELECT DISTINCT label, label_group FROM mart.dim_release").fetchall():
        assert classify_label(label) == group
    for n, segment in demo_con.execute("""SELECT DISTINCT a.releases_prev_60d, c.segment FROM rpt.analysable a
                                          JOIN ref.cadence_segment c ON a.releases_prev_60d BETWEEN c.min_prior AND c.max_prior""").fetchall():
        assert cadence_segment(n) == segment
