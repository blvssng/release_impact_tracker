"""ELT runner: staging -> marts -> quality checks -> analysis, all in SQL files under database/sql."""
import logging
import re
from pathlib import Path

log = logging.getLogger("ria.database")
SQL_DIR = Path(__file__).parent / "sql"


class DataQualityError(RuntimeError):
    pass


def _run_dir(con, folder):
    for f in sorted((SQL_DIR / folder).glob("*.sql")):
        log.info("sql/%s/%s", folder, f.name)
        con.execute(f.read_text())


def build_models(con):
    for schema in ("stg", "mart", "rpt"):
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    _run_dir(con, "staging")
    _run_dir(con, "marts")


def run_checks(con):
    """Each check returns the offending rows. Critical failures stop the run."""
    results = []
    for f in sorted((SQL_DIR / "checks").glob("*.sql")):
        text = f.read_text()
        name = re.search(r"-- name: (.+)", text).group(1).strip()
        severity = re.search(r"-- severity: (\w+)", text).group(1)
        rows = con.execute(text).fetchall()
        results.append({"check": name, "severity": severity, "failing_rows": len(rows),
                        "status": "pass" if not rows else ("FAIL" if severity == "critical" else "warn")})
    con.execute("CREATE OR REPLACE TABLE rpt.check_results (check_name VARCHAR, severity VARCHAR, failing_rows INTEGER, status VARCHAR)")
    con.executemany("INSERT INTO rpt.check_results VALUES (?, ?, ?, ?)",
                    [(r["check"], r["severity"], r["failing_rows"], r["status"]) for r in results])
    failed = [r for r in results if r["status"] == "FAIL"]
    if failed:
        raise DataQualityError("critical checks failed: " + "; ".join(r["check"] for r in failed))
    return results


def run_analysis(con):
    _run_dir(con, "analysis")
