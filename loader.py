"""Writes to the landing zone and reference tables. Everything here is idempotent."""
import json
from datetime import datetime, timezone

from classification.label_groups import LABEL_GROUPS
from classification.segments import CADENCE_SEGMENTS, OPPORTUNITY_SEGMENTS
from ingestion import config


def _now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def reset_raw(con):
    """Demo and live data must never mix in one warehouse."""
    con.execute("DELETE FROM raw.api_payload")


def seed_reference_tables(con, seeds=None):
    con.execute("DELETE FROM raw.seed_artist")
    con.executemany("INSERT INTO raw.seed_artist VALUES (?, ?)", seeds or config.SEED_ARTISTS)
    for table, rows in (("ref.label_group", LABEL_GROUPS), ("ref.cadence_segment", CADENCE_SEGMENTS),
                        ("ref.opportunity_segment", OPPORTUNITY_SEGMENTS)):
        con.execute(f"DELETE FROM {table}")
        con.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(rows[0]))})", rows)


def update_wiki_title(con, name, wiki_title):
    con.execute("UPDATE raw.seed_artist SET wiki_title = ? WHERE name = ?", [wiki_title, name])


def upsert_payload(con, source, entity, key, payload, params=None, http_status=200, run_id="manual"):
    """Re-running replaces the row for the same (source, entity, key), never duplicates it."""
    con.execute("INSERT OR REPLACE INTO raw.api_payload VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                [source, entity, str(key), json.dumps(params or {}), http_status, _now(), run_id, json.dumps(payload)])


def have(con, source, entity, key):
    return con.execute("SELECT 1 FROM raw.api_payload WHERE source=? AND entity=? AND key=?",
                       [source, entity, str(key)]).fetchone() is not None


def start_run(con, run_id, mode):
    con.execute("INSERT INTO raw.ingestion_log VALUES (?, ?, ?, NULL, 0, 0, 'running')", [run_id, mode, _now()])


def finish_run(con, run_id, api_calls, status):
    n = con.execute("SELECT count(*) FROM raw.api_payload").fetchone()[0]
    con.execute("UPDATE raw.ingestion_log SET finished_at=?, api_calls=?, payload_rows=?, status=? WHERE run_id=?",
                [_now(), api_calls, n, status, run_id])
