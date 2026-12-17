"""Read-only test-data DB MCP server: a free stand-in for SQL Server.

Uses SQLite (data/testdata.db, created by scripts/seed_db.py). The connection is
opened in read-only mode, so the model can inspect and validate data but never change it.
Upgrade path: swap sqlite3 for psycopg and point it at PostgreSQL in Docker.
"""
import sqlite3
from pathlib import Path

from mcp.server import MCPServer

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "testdata.db"
MAX_ROWS = 100

mcp = MCPServer("testdb")


def _ro():
    if not DB_PATH.exists():
        raise FileNotFoundError("data/testdata.db missing; run: uv run python scripts/seed_db.py")
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _tables(conn) -> list[str]:
    return [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]


@mcp.tool()
def list_tables() -> list[str]:
    """List tables in the test-data database."""
    with _ro() as conn:
        return _tables(conn)


@mcp.tool()
def describe_table(table: str) -> list[dict]:
    """Show columns (name, type) of a table."""
    with _ro() as conn:
        if table not in _tables(conn):
            return [{"error": f"unknown table {table}"}]
        return [{"column": r["name"], "type": r["type"]} for r in conn.execute(f"PRAGMA table_info({table})")]


@mcp.tool()
def run_select(sql: str, limit: int = 20) -> dict:
    """Run a single read-only SELECT (or WITH ... SELECT) query. Results are capped at `limit` rows."""
    stmt = sql.strip().rstrip(";")
    if not stmt.lower().startswith(("select", "with")) or ";" in stmt:
        return {"error": "only a single SELECT statement is allowed"}
    with _ro() as conn:
        cur = conn.execute(stmt)
        rows = cur.fetchmany(min(limit, MAX_ROWS))
        cols = [d[0] for d in cur.description]
    return {"columns": cols, "rows": [list(r) for r in rows], "truncated": len(rows) == min(limit, MAX_ROWS)}


if __name__ == "__main__":
    mcp.run()
