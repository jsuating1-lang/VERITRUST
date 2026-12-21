import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = (
    Path(os.getenv("VERITRUST_DB_PATH", "/tmp/veritrust_history.db"))
    if os.getenv("VERCEL")
    else Path(__file__).resolve().parent.parent.parent / "veritrust_history.db"
)


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS scan_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_type TEXT NOT NULL,
                target_preview TEXT NOT NULL,
                trust_score INTEGER NOT NULL,
                verdict TEXT NOT NULL,
                checks_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def log_scan(scan_type: str, target_preview: str, trust_score: int, verdict: str, checks: list) -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO scan_history (scan_type, target_preview, trust_score, verdict, checks_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                scan_type,
                target_preview[:200],
                trust_score,
                verdict,
                json.dumps([c.model_dump() if hasattr(c, "model_dump") else c for c in checks]),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.commit()


def get_history(limit: int = 50, scan_type: str | None = None) -> list[dict]:
    limit = max(1, min(limit, 200))
    query = "SELECT id, scan_type, target_preview, trust_score, verdict, checks_json, created_at FROM scan_history"
    params: tuple = ()
    if scan_type:
        query += " WHERE scan_type = ?"
        params = (scan_type,)
    query += " ORDER BY id DESC LIMIT ?"
    params = (*params, limit)

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, params).fetchall()

    history = []
    for row in rows:
        item = dict(row)
        item["checks"] = json.loads(item.pop("checks_json"))
        history.append(item)
    return history


def clear_history(scan_type: str | None = None) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        if scan_type:
            cursor = conn.execute("DELETE FROM scan_history WHERE scan_type = ?", (scan_type,))
        else:
            cursor = conn.execute("DELETE FROM scan_history")
        conn.commit()
        return cursor.rowcount
