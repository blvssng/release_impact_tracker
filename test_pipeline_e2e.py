"""The whole pipeline, offline, on synthetic data with known planted effects."""
from scripts import run_pipeline


def test_demo_pipeline_recovers_the_planted_effects(demo_con):
    by_type = dict(demo_con.execute("SELECT segment, median_uplift FROM rpt.uplift_by_type").fetchall())
    # planted first-week uplift is about 1.74 (album), 1.37 (EP), 1.22 (single)
    assert 1.55 <= by_type["album"] <= 1.95 and 1.15 <= by_type["single"] <= 1.35
    assert by_type["album"] > by_type["ep"] > by_type["single"]


def test_planted_data_problems_are_caught_by_the_checks_not_hidden(demo_con):
    assert demo_con.execute("SELECT count(*) FROM rpt.check_results WHERE status = 'FAIL'").fetchone()[0] == 0
    warns = {r[0] for r in demo_con.execute("SELECT check_name FROM rpt.check_results WHERE status = 'warn'").fetchall()}
    assert any("Gaps" in w for w in warns) and any("no pageview data" in w for w in warns)


def test_outputs_are_written(demo_paths):
    assert (demo_paths / "out" / "uplift_by_type.csv").exists()
    assert "DEMO (synthetic data)" in (demo_paths / "docs" / "index.html").read_text()


def test_pipeline_is_idempotent(tmp_path):
    args = dict(db=tmp_path / "w.duckdb", out=tmp_path / "o", docs=tmp_path / "d")
    run_pipeline.run("demo", **args)
    run_pipeline.run("demo", **args)
    from database.connection import connect
    con = connect(args["db"], read_only=True)
    assert con.execute("SELECT count(*) - count(DISTINCT (source, entity, key)) FROM raw.api_payload").fetchone()[0] == 0
    assert con.execute("SELECT count(*) FROM raw.ingestion_log WHERE status = 'success'").fetchone()[0] == 2


def test_a_failed_run_is_logged_as_failed(tmp_path):
    import pytest
    from tests.helpers import fake_client
    c, _ = fake_client([])                                   # every call is a 404, so nothing resolves; the checks then fail
    with pytest.raises(Exception):
        run_pipeline.run("live", tmp_path / "w.duckdb", tmp_path / "o", tmp_path / "d", client=c)
    from database.connection import connect
    con = connect(tmp_path / "w.duckdb", read_only=True)
    assert con.execute("SELECT status FROM raw.ingestion_log").fetchone()[0] == "failed"
