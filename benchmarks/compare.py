import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LATEST = HERE / "results" / "latest.json"

CATS = ["simple", "complex", "edge"]


def _cat_accuracy(scenarios):
    out = {}
    for c in CATS:
        rows = [r for r in scenarios if r["category"] == c]
        out[c] = round(sum(r["passed"] for r in rows) / len(rows), 3) if rows else 0.0
    return out


def compare(results=None):
    if results is None:
        results = json.loads(LATEST.read_text(encoding="utf-8"))
    systems = results["systems"]
    table = {}
    for name, blob in systems.items():
        row = _cat_accuracy(blob["scenarios"])
        row["overall"] = blob["summary"]["accuracy"]
        row["avg_ms"] = blob["summary"]["avg_ms"]
        table[name] = row
    return table


def render(table):
    cols = CATS + ["overall", "avg_ms"]
    head = "system   | " + " | ".join(f"{c:>8}" for c in cols)
    lines = [head, "-" * len(head)]
    for name, row in table.items():
        cells = []
        for c in cols:
            v = row[c]
            cells.append(f"{v:>7.0%}" if c != "avg_ms" else f"{v:>6.2f}ms")
        lines.append(f"{name:8} | " + " | ".join(f"{c:>8}" for c in cells))
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(compare()))
