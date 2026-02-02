import sqlite3

from mas.tools.base import Tool, register


def sql_query(db_path, query):
    """run a query against a sqlite file and return rows as dicts. read-only by
    convention - not hard-enforcing it, the agents only ever issue selects."""
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(query)
        cols = [c[0] for c in cur.description] if cur.description else []
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    finally:
        conn.close()
    return rows


register(
    Tool(
        "sql_query",
        "run a read-only sql query against a sqlite db file",
        {"db_path": "path to a .sqlite file", "query": "a sql select"},
        sql_query,
    )
)
