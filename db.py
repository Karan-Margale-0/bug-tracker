"""All the SQL lives here, so the rest of the app never touches the database directly."""
import sqlite3
from pathlib import Path

from flask import current_app, g

SEVERITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["Open", "In progress", "Ready to retest", "Closed"]
FIELDS = ["title", "steps", "expected", "actual", "severity", "status", "assignee"]


def connect():
    """Open one connection per request and reuse it."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def create_tables():
    connect().executescript((Path(__file__).parent / "schema.sql").read_text())


def list_bugs(search="", status="", severity=""):
    sql = "SELECT * FROM bugs WHERE 1 = 1"
    values = []
    if search:
        sql += " AND (title LIKE ? OR steps LIKE ? OR assignee LIKE ?)"
        values += [f"%{search}%"] * 3
    if status:
        sql += " AND status = ?"
        values.append(status)
    if severity:
        sql += " AND severity = ?"
        values.append(severity)
    # Closed bugs go last, then the most serious, then the newest.
    sql += """
        ORDER BY status = 'Closed',
                 CASE severity WHEN 'Critical' THEN 0 WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
                 id DESC"""
    return connect().execute(sql, values).fetchall()


def count_by_status():
    rows = connect().execute("SELECT status, COUNT(*) AS total FROM bugs GROUP BY status")
    totals = {row["status"]: row["total"] for row in rows}
    return {status: totals.get(status, 0) for status in STATUSES}


def get_bug(bug_id):
    return connect().execute("SELECT * FROM bugs WHERE id = ?", (bug_id,)).fetchone()


def add_bug(data):
    db = connect()
    cursor = db.execute(
        f"INSERT INTO bugs ({', '.join(FIELDS)}) VALUES ({', '.join('?' * len(FIELDS))})",
        [data[field] for field in FIELDS],
    )
    db.commit()
    return cursor.lastrowid


def update_bug(bug_id, data):
    db = connect()
    db.execute(
        f"UPDATE bugs SET {', '.join(f'{field} = ?' for field in FIELDS)} WHERE id = ?",
        [data[field] for field in FIELDS] + [bug_id],
    )
    db.commit()


def delete_bug(bug_id):
    db = connect()
    db.execute("DELETE FROM bugs WHERE id = ?", (bug_id,))
    db.commit()


def list_comments(bug_id):
    return connect().execute("SELECT * FROM comments WHERE bug_id = ? ORDER BY id", (bug_id,)).fetchall()


def add_comment(bug_id, body):
    db = connect()
    db.execute("INSERT INTO comments (bug_id, body) VALUES (?, ?)", (bug_id, body))
    db.commit()
