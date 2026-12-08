
import json
import sqlite3
from pathlib import Path
from typing import Any

# Store the database in the main project directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "trace_ai.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the reports table if it does not already exist."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS test_reports (
                report_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                agent_id TEXT,
                success_rate REAL,
                report_json TEXT NOT NULL
            )
            """
        )


def save_report(report: dict[str, Any]):
    """Save a complete test report as JSON."""
    summary = report.get("summary", {})
    agent = report.get("agent", {})

    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR REPLACE INTO test_reports
            (report_id, created_at, agent_id, success_rate, report_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                report["report_id"],
                report["created_at"],
                agent.get("id"),
                summary.get("task_success_rate_percent"),
                json.dumps(report),
            ),
        )


def get_report(report_id: str):
    """Retrieve one report by its ID."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT report_json FROM test_reports WHERE report_id = ?",
            (report_id,),
        ).fetchone()

    if row is None:
        return None

    return json.loads(row["report_json"])


def list_reports(limit: int = 20):
    """Retrieve the latest test reports."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT report_id, created_at, agent_id, success_rate
            FROM test_reports
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]

def get_historical_reports():
    """Retrieve complete historical reports for adaptive testing."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT report_json
            FROM test_reports
            ORDER BY created_at ASC
            """
        ).fetchall()

    return [
        json.loads(row["report_json"])
        for row in rows
    ]

