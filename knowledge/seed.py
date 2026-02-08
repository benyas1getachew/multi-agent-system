import json
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE / "de_kb.sqlite"
DATA = HERE / "seed_data.json"


def seed():
    notes = json.loads(DATA.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB)
    conn.execute("drop table if exists notes")
    conn.execute("create table notes (topic text, title text, body text)")
    conn.executemany(
        "insert into notes (topic, title, body) values (?, ?, ?)",
        [(n["topic"], n["title"], n["body"]) for n in notes],
    )
    conn.commit()
    conn.close()
    print(f"seeded {len(notes)} notes into {DB.name}")


if __name__ == "__main__":
    seed()
