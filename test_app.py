"""The Streamlit app, run headlessly with Streamlit's AppTest (no browser needed)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


@pytest.fixture
def app(demo_paths, monkeypatch):
    monkeypatch.setenv("RIA_DB", str(demo_paths / "w.duckdb"))
    return AppTest.from_file(APP, default_timeout=60).run()


def test_app_renders_without_errors(app):
    assert not app.exception
    assert len(app.metric) == 5 and len(app.tabs) == 5


def test_app_warns_that_demo_data_is_not_real(app):
    assert any("DEMO DATA" in w.value for w in app.warning)


def test_choosing_an_artist_updates_the_profile_text(app):
    box = app.selectbox(key="artist")
    first_text = [m.value for m in app.markdown if "Deezer fans" in m.value]
    app.selectbox(key="artist").select(box.options[3]).run()
    assert not app.exception
    new_text = [m.value for m in app.markdown if "Deezer fans" in m.value or "not enough attention data" in m.value]
    assert new_text and new_text != first_text


def test_app_without_a_warehouse_explains_what_to_do(tmp_path, monkeypatch):
    monkeypatch.setenv("RIA_DB", str(tmp_path / "missing.duckdb"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert any("No warehouse found" in i.value for i in at.info) and at.button[0].label == "Build the demo warehouse"
