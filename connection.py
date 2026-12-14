import duckdb

from .schema import DDL


def connect(path, read_only=False):
    """Open the warehouse (a single DuckDB file) and make sure the landing tables exist."""
    con = duckdb.connect(str(path), read_only=read_only)
    if not read_only:
        con.execute(DDL)
    return con
