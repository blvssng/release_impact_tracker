from database import loader
from database.connection import connect


def test_upsert_replaces_instead_of_duplicating(con):
    loader.upsert_payload(con, "deezer", "album", 1, {"v": 1})
    loader.upsert_payload(con, "deezer", "album", 1, {"v": 2})
    assert con.execute("SELECT count(*), max(json_extract_string(payload, '$.v')) FROM raw.api_payload").fetchone() == (1, "2")
    assert loader.have(con, "deezer", "album", 1) and not loader.have(con, "deezer", "album", 2)


def test_reference_tables_are_loaded_from_the_classification_package(con):
    loader.seed_reference_tables(con, [("A", "A_Wiki")])
    assert con.execute("SELECT count(*) FROM ref.label_group").fetchone()[0] == 2
    assert con.execute("SELECT count(*) FROM ref.cadence_segment").fetchone()[0] == 3
    assert con.execute("SELECT count(*) FROM ref.opportunity_segment").fetchone()[0] == 4
    loader.seed_reference_tables(con, [("A", "A_Wiki")])                    # run again: still the same rows
    assert con.execute("SELECT count(*) FROM ref.label_group").fetchone()[0] == 2


def test_run_log_records_start_and_finish(con):
    loader.start_run(con, "r1", "demo")
    assert con.execute("SELECT status FROM raw.ingestion_log").fetchone()[0] == "running"
    loader.upsert_payload(con, "deezer", "album", 1, {})
    loader.finish_run(con, "r1", 12, "success")
    assert con.execute("SELECT status, api_calls, payload_rows FROM raw.ingestion_log").fetchone() == ("success", 12, 1)


def test_read_only_connection_can_query_but_not_write(demo_paths):
    ro = connect(demo_paths / "w.duckdb", read_only=True)
    assert ro.execute("SELECT count(*) FROM mart.dim_artist").fetchone()[0] > 0
    try:
        ro.execute("DELETE FROM raw.api_payload")
        raised = False
    except Exception:
        raised = True
    assert raised
