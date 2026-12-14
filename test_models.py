"""SQL model logic, checked against hand-calculated cases."""
from datetime import date, timedelta

import pytest

from database import loader, runner
from tests.helpers import land_album, land_artist, land_series

START = date(2026, 1, 1)


def build(con):
    loader.seed_reference_tables(con, [("A", "A_Wiki")])
    runner.build_models(con)
    runner.run_analysis(con)


def test_uplift_half_life_and_incremental_views_are_calculated_exactly(con):
    # 28 baseline days at 100 views, then 7 days at 200, then back to 100 (release on day 28)
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100] * 28 + [200] * 7 + [100] * 21)
    land_album(con, 1, 1, "Song", str(START + timedelta(days=28)))
    build(con)
    row = con.execute("""SELECT baseline_days, baseline_avg, wk1_avg, uplift_ratio, peak_multiple, half_life_day,
                                incremental_views_28d, has_usable_window, is_clean_window FROM mart.fact_release_window""").fetchone()
    assert row == (28, 100.0, 200.0, 2.0, 2.0, 7, 700.0, True, True)


def test_releases_within_a_week_of_each_other_are_not_clean_windows(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100] * 70)
    land_album(con, 1, 1, "One", str(START + timedelta(days=30)))
    land_album(con, 2, 1, "Two", str(START + timedelta(days=35)))
    land_album(con, 3, 1, "Three", str(START + timedelta(days=45)))      # 10 days from Two: clean
    build(con)
    assert dict(con.execute("SELECT release_id, is_clean_window FROM mart.fact_release_window").fetchall()) == {1: False, 2: False, 3: True}


def test_short_baselines_and_tiny_audiences_are_not_usable(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [10] * 70)                          # baseline average below 50
    land_album(con, 1, 1, "Quiet", str(START + timedelta(days=30)))
    land_album(con, 2, 1, "Early", str(START + timedelta(days=5)))        # baseline would start before the data
    build(con)
    assert dict(con.execute("SELECT release_id, has_usable_window FROM mart.fact_release_window").fetchall()) == {1: False, 2: False}


def test_edition_duplicates_collapse_to_one_release_keeping_the_longest(con):
    land_artist(con, "A", "A_Wiki")
    land_album(con, 1, 1, "Big Album", "2026-02-06", "album", tracks=10)
    land_album(con, 2, 1, "big album", "2026-02-06", "album", tracks=14)  # deluxe edition
    land_album(con, 3, 1, "Hits", "2026-02-13", "compile")                # compilations are out of scope
    build(con)
    assert con.execute("SELECT release_id, nb_tracks FROM mart.dim_release").fetchall() == [(2, 14)]


@pytest.mark.parametrize("label,group", [("Island Records", "IslandEMI"), ("EMI Records", "IslandEMI"),
                                         ("Polydor Records", "Other UMG"), ("Indie Co", "Other label"), (None, "Unknown")])
def test_label_groups_in_the_mart(con, label, group):
    land_artist(con, "A", "A_Wiki")
    land_album(con, 1, 1, "X", "2026-02-06", label=label)
    build(con)
    assert con.execute("SELECT label_group FROM mart.dim_release").fetchone()[0] == group


def test_cadence_counts_prior_releases_in_the_previous_60_days(con):
    land_artist(con, "A", "A_Wiki")
    for i, d in enumerate(["2026-01-02", "2026-01-30", "2026-04-05"], start=1):    # 28 days apart, then 65 days
        land_album(con, i, 1, f"R{i}", d)
    build(con)
    assert [r[0] for r in con.execute("SELECT releases_prev_60d FROM mart.dim_release ORDER BY release_date").fetchall()] == [0, 1, 0]


def test_a_release_with_no_attention_data_is_kept_but_not_analysable(con):
    land_artist(con, "A", "A_Wiki")
    land_album(con, 1, 1, "Ghost", "2026-02-06")
    build(con)
    assert con.execute("SELECT count(*) FROM mart.dim_release").fetchone()[0] == 1
    assert con.execute("SELECT count(*) FROM rpt.analysable").fetchone()[0] == 0


def test_summary_and_type_report_use_only_analysable_releases(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100] * 28 + [200] * 7 + [100] * 30)
    land_album(con, 1, 1, "Hit", str(START + timedelta(days=28)), "single")
    build(con)
    assert con.execute("SELECT segment, n_releases, median_uplift, low_sample FROM rpt.uplift_by_type").fetchall() == [("single", 1, 2.0, True)]
    assert con.execute("SELECT analysable_releases, median_uplift, pct_meaningful_lift FROM rpt.summary").fetchone() == (1, 2.0, 100)
