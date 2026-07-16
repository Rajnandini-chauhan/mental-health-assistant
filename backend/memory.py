"""
Conversation memory.

Keeps recent turns per session in memory for fast access during a request,
and persists full history to a local SQLite file so conversations survive a
server restart. No user accounts / auth — sessions are just random IDs
generated client-side (see frontend), which is enough for a portfolio demo.
"""
from __future__ import annotations

import sqlite3
import time
from pathlib import Path

DB_PATH = Path(__file__).parent / "conversations.db"
MAX_TURNS_IN_CONTEXT = 8  # how many past turns to feed back into response generation


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            emotion TEXT,
            created_at REAL NOT NULL
        )
        """
    )
    return conn


def add_message(session_id: str, role: str, content: str, emotion: str | None = None) -> None:
    conn = _get_conn()
    with conn:
        conn.execute(
            "INSERT INTO messages (session_id, role, content, emotion, created_at) VALUES (?, ?, ?, ?, ?)",
            (session_id, role, content, emotion, time.time()),
        )
    conn.close()


def get_history(session_id: str, limit: int = MAX_TURNS_IN_CONTEXT) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT role, content, emotion, created_at FROM messages "
        "WHERE session_id = ? ORDER BY id DESC LIMIT ?",
        (session_id, limit),
    ).fetchall()
    conn.close()
    history = [
        {"role": r[0], "content": r[1], "emotion": r[2], "created_at": r[3]} for r in rows
    ]
    history.reverse()
    return history


def clear_session(session_id: str) -> None:
    conn = _get_conn()
    with conn:
        conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    conn.close()
