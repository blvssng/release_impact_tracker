import re

import dashboard_data as dd
from scripts.build_static_dashboard import build_html
from scripts.export_reports import EXPORTS, export_csv


def test_static_dashboard_has_banner_charts_and_one_timeline_per_artist(demo_con):
    data = dd.load_dashboard_data(demo_con)
    html = build_html(data)
    assert "DEMO (synthetic data)" in html and "Release Impact Tracker" in html
    assert len(re.findall(r'class="tlb"', html)) == len(data["artists"])
    assert html.count("<svg") >= 8 and "Read this before using the numbers" in html


def test_artist_names_are_html_escaped(demo_con):
    data = dd.load_dashboard_data(demo_con)
    data["artists"][0]["artist_name"] = "<script>alert(1)</script>"
    html = build_html(data)
    assert "<script>alert(1)" not in html and "&lt;script&gt;alert(1)" in html


def test_csv_export_writes_every_report_with_a_header(demo_con, tmp_path):
    files = export_csv(demo_con, tmp_path)
    assert len(files) == len(EXPORTS) and all(f.exists() for f in files)
    assert (tmp_path / "uplift_by_type.csv").read_text().splitlines()[0].startswith("segment,n_releases,median_uplift")
