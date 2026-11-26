"""Small SQLite store for past matches, so users can compare jobs."""

import json
import sqlite3
from datetime import datetime, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_title TEXT NOT NULL,
    score INTEGER NOT NULL,
    result_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn


def save_match(conn, job_title: str, result: dict) -> int:
    cur = conn.execute(
        "INSERT INTO matches (job_title, score, result_json, created_at) VALUES (?, ?, ?, ?)",
        (job_title, result["score"], json.dumps(result), datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    return cur.lastrowid


def get_match(conn, match_id: int):
    row = conn.execute("SELECT * FROM matches WHERE id = ?", (match_id,)).fetchone()
    if row is None:
        return None
    return {**dict(row), "result": json.loads(row["result_json"])}


def list_matches(conn, limit: int = 50):
    rows = conn.execute(
        "SELECT id, job_title, score, created_at FROM matches ORDER BY score DESC, id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]
