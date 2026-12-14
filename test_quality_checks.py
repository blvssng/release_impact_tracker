from datetime import date

import pytest

from database import loader, runner
from tests.helpers import land_album, land_artist, land_series

START = date(2026, 1, 1)


def prepare(con):
    loader.seed_reference_tables(con, [("A", "A_Wiki")])
    runner.build_models(con)


def status_of(results, fragment):
    return next(r["status"] for r in results if fragment in r["check"])


def test_critical_check_stops_the_run_on_negative_pageviews(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100, -5, 100])
    prepare(con)
    with pytest.raises(runner.DataQualityError):
        runner.run_checks(con)


def test_critical_check_stops_the_run_on_impossible_release_dates(con):
    land_artist(con, "A", "A_Wiki")
    land_album(con, 1, 1, "Future", "2099-01-01")
    prepare(con)
    with pytest.raises(runner.DataQualityError):
        runner.run_checks(con)


def test_clean_data_passes_every_check(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100] * 90)
    land_album(con, 1, 1, "Ok", "2026-02-13")
    prepare(con)
    results = runner.run_checks(con)
    assert {r["status"] for r in results} <= {"pass"}


def test_warnings_flag_gaps_and_missing_articles_without_stopping_the_run(con):
    land_artist(con, "A", "A_Wiki")
    land_series(con, "A_Wiki", START, [100] * 10)
    con.execute("DELETE FROM raw.api_payload WHERE entity = 'pageviews'")
    from tests.helpers import land_series as ls
    items = [{"timestamp": f"202601{d:02d}00", "views": 100} for d in (1, 2, 3, 12, 13)]          # 8 missing days
    loader.upsert_payload(con, "wikipedia", "pageviews", "A_Wiki", {"items": items})
    land_artist(con, "B", "B_Wiki", artist_id=2)                                                  # B has no pageviews at all
    loader.seed_reference_tables(con, [("A", "A_Wiki"), ("B", "B_Wiki")])
    runner.build_models(con)
    results = runner.run_checks(con)
    assert status_of(results, "Gaps") == "warn" and status_of(results, "no pageview data") == "warn"
    assert con.execute("SELECT count(*) FROM rpt.check_results").fetchone()[0] == len(results) == 7
