import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIOS = HERE / "scenarios.json"


def load(path=SCENARIOS):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    return rows


def by_category(rows=None):
    rows = rows if rows is not None else load()
    out = {}
    for r in rows:
        out.setdefault(r["category"], []).append(r)
    return out
