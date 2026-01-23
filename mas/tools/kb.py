import sqlite3
from pathlib import Path

from mas.tools.base import Tool, register

KB_PATH = Path(__file__).resolve().parents[2] / "knowledge" / "de_kb.sqlite"


def _connect():
    KB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(KB_PATH)
    conn.execute(
        "create table if not exists notes (topic text, title text, body text)"
    )
    return conn


def kb_query(topic):
    conn = _connect()
    try:
        cur = conn.execute(
            "select title, body from notes where topic like ? limit 5",
            (f"%{topic}%",),
        )
        rows = cur.fetchall()
    finally:
        conn.close()
    return [{"title": t, "body": b} for t, b in rows]


register(
    Tool(
        name="kb_query",
        description="look up notes in the local data engineering knowledge base by topic",
        parameters={"topic": "topic keyword to match"},
        func=kb_query,
    )
)
