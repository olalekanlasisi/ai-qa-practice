"""Mini Test Case Management (TCM) MCP server: a free, local stand-in for Zephyr.

Stores test cases, test cycles and execution results in SQLite (data/tcm.db).
Run standalone for debugging:  uv run mcp dev mcp_servers/tcm_server.py
"""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from mcp.server import MCPServer

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "tcm.db"
VALID_STATUSES = {"PASS", "FAIL", "BLOCKED", "NOT_RUN"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS test_cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    story_key TEXT NOT NULL,
    title TEXT NOT NULL,
    preconditions TEXT DEFAULT '',
    steps TEXT NOT NULL,            -- JSON list of strings
    expected_result TEXT NOT NULL,
    priority TEXT DEFAULT 'Medium',
    tags TEXT DEFAULT '[]',         -- JSON list of strings
    automated_spec TEXT DEFAULT '', -- e.g. "tests/e2e/login.spec.ts > locked out user sees error"
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS test_cycles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS executions (
    cycle_id INTEGER NOT NULL,
    case_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'NOT_RUN',
    notes TEXT DEFAULT '',
    evidence TEXT DEFAULT '',
    executed_at TEXT,
    PRIMARY KEY (cycle_id, case_id)
);
"""

mcp = MCPServer("tcm")


@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _num(ref: str, prefix: str) -> int:
    return int(str(ref).upper().removeprefix(prefix))


@mcp.tool()
def create_test_case(
    story_key: str,
    title: str,
    steps: list[str],
    expected_result: str,
    priority: str = "Medium",
    preconditions: str = "",
    tags: list[str] | None = None,
) -> dict:
    """Create a test case linked to a user story (e.g. story_key="QA-12" or "GH-7").

    Skips creation if a case with the same title already exists for the story.
    Priority: High | Medium | Low. Returns the case id (TC-n).
    """
    with connect() as conn:
        dup = conn.execute(
            "SELECT id FROM test_cases WHERE story_key = ? AND lower(title) = lower(?)",
            (story_key, title),
        ).fetchone()
        if dup:
            return {"id": f"TC-{dup['id']}", "status": "already_exists"}
        cur = conn.execute(
            "INSERT INTO test_cases (story_key, title, preconditions, steps, expected_result,"
            " priority, tags, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (story_key, title, preconditions, json.dumps(steps), expected_result,
             priority, json.dumps(tags or []), _now()),
        )
        return {"id": f"TC-{cur.lastrowid}", "status": "created"}


@mcp.tool()
def list_test_cases(story_key: str | None = None, tag: str | None = None, limit: int = 50) -> list[dict]:
    """List test cases (compact summary). Filter by story_key and/or tag."""
    sql, args = "SELECT * FROM test_cases WHERE 1=1", []
    if story_key:
        sql, args = sql + " AND story_key = ?", args + [story_key]
    if tag:
        sql, args = sql + " AND tags LIKE ?", args + [f'%"{tag}"%']
    sql += " ORDER BY id LIMIT ?"
    with connect() as conn:
        rows = conn.execute(sql, args + [limit]).fetchall()
    # Compact output on purpose: the model only needs enough to decide its next step.
    return [
        {"id": f"TC-{r['id']}", "story": r["story_key"], "title": r["title"],
         "priority": r["priority"], "automated": bool(r["automated_spec"])}
        for r in rows
    ]


@mcp.tool()
def get_test_case(case_id: str) -> dict:
    """Get full details of one test case, e.g. case_id="TC-3"."""
    with connect() as conn:
        r = conn.execute("SELECT * FROM test_cases WHERE id = ?", (_num(case_id, "TC-"),)).fetchone()
    if not r:
        return {"error": f"{case_id} not found"}
    return {
        "id": f"TC-{r['id']}", "story": r["story_key"], "title": r["title"],
        "preconditions": r["preconditions"], "steps": json.loads(r["steps"]),
        "expected_result": r["expected_result"], "priority": r["priority"],
        "tags": json.loads(r["tags"]), "automated_spec": r["automated_spec"],
    }


@mcp.tool()
def link_automation(case_id: str, spec_ref: str) -> dict:
    """Link a test case to its automated test, e.g. spec_ref="tests/e2e/login.spec.ts > standard user can log in"."""
    with connect() as conn:
        cur = conn.execute("UPDATE test_cases SET automated_spec = ? WHERE id = ?",
                           (spec_ref, _num(case_id, "TC-")))
    return {"id": case_id, "linked": cur.rowcount == 1}


@mcp.tool()
def create_test_cycle(name: str, case_ids: list[str]) -> dict:
    """Create a test cycle (a test run) containing the given cases, all starting as NOT_RUN."""
    with connect() as conn:
        cur = conn.execute("INSERT INTO test_cycles (name, created_at) VALUES (?, ?)", (name, _now()))
        cycle = cur.lastrowid
        conn.executemany(
            "INSERT OR IGNORE INTO executions (cycle_id, case_id) VALUES (?, ?)",
            [(cycle, _num(c, "TC-")) for c in case_ids],
        )
    return {"id": f"CY-{cycle}", "cases": len(case_ids)}


@mcp.tool()
def record_execution(cycle_id: str, case_id: str, status: str, notes: str = "", evidence: str = "") -> dict:
    """Record a result for a case in a cycle. status: PASS | FAIL | BLOCKED | NOT_RUN.

    evidence: path or URL to a screenshot, trace or log.
    """
    status = status.upper()
    if status not in VALID_STATUSES:
        return {"error": f"status must be one of {sorted(VALID_STATUSES)}"}
    with connect() as conn:
        conn.execute(
            "INSERT INTO executions (cycle_id, case_id, status, notes, evidence, executed_at)"
            " VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(cycle_id, case_id) DO UPDATE SET"
            " status = excluded.status, notes = excluded.notes,"
            " evidence = excluded.evidence, executed_at = excluded.executed_at",
            (_num(cycle_id, "CY-"), _num(case_id, "TC-"), status, notes, evidence, _now()),
        )
    return {"cycle": cycle_id, "case": case_id, "status": status}


@mcp.tool()
def get_cycle_report(cycle_id: str) -> dict:
    """Summarize a test cycle: counts per status plus the failing/blocked cases."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT e.case_id, e.status, e.notes, t.title FROM executions e"
            " JOIN test_cases t ON t.id = e.case_id WHERE e.cycle_id = ?",
            (_num(cycle_id, "CY-"),),
        ).fetchall()
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    problems = [
        {"case": f"TC-{r['case_id']}", "title": r["title"], "status": r["status"], "notes": r["notes"]}
        for r in rows if r["status"] in ("FAIL", "BLOCKED")
    ]
    return {"cycle": cycle_id, "total": len(rows), "counts": counts, "problems": problems}


if __name__ == "__main__":
    mcp.run()  # stdio transport. Never print() to stdout here, because it corrupts the protocol.
