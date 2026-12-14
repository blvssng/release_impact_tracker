"""Run the whole pipeline:  python -m scripts.run_pipeline --mode demo|live"""
import argparse
import logging
import time
import uuid
from pathlib import Path

import dashboard_data
from database import loader, runner
from database.connection import connect
from examples import demo_data
from ingestion import config, run_ingestion
from ingestion.http_client import Client

from .build_static_dashboard import build_html
from .export_reports import export_csv

log = logging.getLogger("ria")


def run(mode="demo", db=None, out=None, docs=None, client=None):
    db = db or config.ROOT / "warehouse.duckdb"
    out, docs = Path(out or config.ROOT / "outputs"), Path(docs or config.ROOT / "docs")
    run_id, t0 = uuid.uuid4().hex[:8], time.time()
    con = connect(db)
    loader.start_run(con, run_id, mode)
    calls = 0
    try:
        if mode == "demo":
            log.info("DEMO mode: synthetic data, no network")
            demo_data.populate(con)
        else:
            client = client or Client()
            run_ingestion.run_live(con, client, run_id=run_id)
            calls = client.calls
        runner.build_models(con)
        results = runner.run_checks(con)
        for r in results:
            log.info("check %-4s %-70s rows=%d", r["status"], r["check"], r["failing_rows"])
        runner.run_analysis(con)
        export_csv(con, out)
        page = build_html(dashboard_data.load_dashboard_data(con))
        for target in (out / "dashboard.html", docs / "index.html"):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page, encoding="utf-8")
        loader.finish_run(con, run_id, calls, "success")
        log.info("done in %.1fs, outputs in %s", time.time() - t0, out)
    except Exception:
        loader.finish_run(con, run_id, calls, "failed")
        raise
    finally:
        con.close()
    return run_id


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=["demo", "live"], default="demo")
    ap.add_argument("--db", default=None, help="DuckDB file (default: warehouse.duckdb)")
    ap.add_argument("--out", default=None, help="folder for CSV exports")
    ap.add_argument("--docs", default=None, help="folder for the static dashboard (docs/index.html)")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    run(args.mode, args.db, args.out, args.docs)


if __name__ == "__main__":
    main()
