"""Export the report tables as CSV (these load straight into Power BI, Tableau or Looker Studio)."""
import csv
from pathlib import Path

EXPORTS = ["summary", "uplift_by_type", "uplift_by_label", "uplift_by_cadence", "label_by_type",
           "opportunity", "weekly_momentum", "coverage", "check_results"]


def export_csv(con, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in EXPORTS:
        cur = con.execute(f"SELECT * FROM rpt.{name}")
        with open(out_dir / f"{name}.csv", "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow([c[0] for c in cur.description])
            w.writerows(cur.fetchall())
    return [out_dir / f"{n}.csv" for n in EXPORTS]
