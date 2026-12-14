import pytest

from database import runner
from database.connection import connect
from scripts import run_pipeline


@pytest.fixture
def con(tmp_path):
    """An empty warehouse for one test."""
    c = connect(tmp_path / "t.duckdb")
    yield c
    c.close()


@pytest.fixture(scope="session")
def demo_paths(tmp_path_factory):
    """Run the whole demo pipeline once and share the result (read only) across tests."""
    root = tmp_path_factory.mktemp("demo")
    run_pipeline.run("demo", root / "w.duckdb", root / "out", root / "docs")
    return root


@pytest.fixture
def demo_con(demo_paths):
    c = connect(demo_paths / "w.duckdb", read_only=True)
    yield c
    c.close()
