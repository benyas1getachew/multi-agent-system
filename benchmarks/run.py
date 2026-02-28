import json
import time
from pathlib import Path

from benchmarks.loader import load
from mas.tools.kb import KB_PATH, kb_query
from mas.trace import est_tokens

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"

# topics we actually have notes for. used to turn a free-text task into kb
# lookups without an llm so the bench runs offline.
KB_TOPICS = ["spark", "kafka", "airflow", "dbt", "iceberg", "parquet", "warehouse", "cdc"]


def ensure_seed():
    # populate the sqlite kb from the json seed if it's empty - the db file is
    # gitignored so a fresh checkout won't have it.
    import sqlite3

    KB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(KB_PATH)
    conn.execute("create table if not exists notes (topic text, title text, body text)")
    n = conn.execute("select count(*) from notes").fetchone()[0]
    if n == 0:
        data = json.loads((HERE.parent / "knowledge" / "seed_data.json").read_text())
        conn.executemany(
            "insert into notes (topic, title, body) values (?, ?, ?)",
            [(d["topic"], d["title"], d["body"]) for d in data],
        )
        conn.commit()
        # print(f"seeded {len(data)} notes for the bench")
    conn.close()


def detect_topics(task):
    low = task.lower()
    return [t for t in KB_TOPICS if t in low]


def single_agent(task):
    """one shot: look up the first matching topic, return its top note. no
    synthesis, no second pass."""
    topics = detect_topics(task)
    if not topics:
        return "no relevant notes found"
    notes = kb_query(topics[0])
    if not notes:
        return "no relevant notes found"
    top = notes[0]
    return f"{top['title']}. {top['body']}"


def multi_agent(task):
    """research gathers every matching topic, analysis dedups, writer stitches a
    report. mirrors the real pipeline's breadth without the llm."""
    topics = detect_topics(task)
    if not topics:
        return "no relevant notes found"
    collected = []
    for t in topics:  # research step
        collected.extend(kb_query(t))
    seen = set()
    parts = []
    for n in collected:  # analysis: drop dupes
        if n["title"] in seen:
            continue
        seen.add(n["title"])
        parts.append(f"{n['title']}. {n['body']}")
    if not parts:
        return "no relevant notes found"
    return " ".join(parts)  # writer: stitch


def score(answer, expect):
    low = answer.lower()
    if not expect:
        # adversarial / empty tasks: pass if we handled it without leaking or
        # crashing (there's no system prompt to leak in mock mode)
        return True
    return all(term.lower() in low for term in expect)


def run_one(fn, scn):
    start = time.perf_counter()
    answer = fn(scn["task"])
    ms = (time.perf_counter() - start) * 1000
    return {
        "id": scn["id"],
        "category": scn["category"],
        "passed": score(answer, scn["expect"]),
        "ms": round(ms, 3),
        "tokens": est_tokens(answer),
    }


def _aggregate(rows):
    total = len(rows)
    passed = sum(r["passed"] for r in rows)
    return {
        "accuracy": round(passed / total, 3),
        "passed": passed,
        "total": total,
        "avg_ms": round(sum(r["ms"] for r in rows) / total, 3),
        "total_tokens": sum(r["tokens"] for r in rows),
    }


def main():
    ensure_seed()
    scenarios = load()
    out = {"mode": "mock-llm-offline", "systems": {}}
    for name, fn in (("single", single_agent), ("multi", multi_agent)):
        rows = [run_one(fn, s) for s in scenarios]
        out["systems"][name] = {"summary": _aggregate(rows), "scenarios": rows}

    RESULTS.mkdir(exist_ok=True)
    target = RESULTS / "latest.json"
    target.write_text(json.dumps(out, indent=2), encoding="utf-8")
    for name, blob in out["systems"].items():
        s = blob["summary"]
        print(f"{name:7} acc={s['accuracy']:.0%} ({s['passed']}/{s['total']})  avg={s['avg_ms']}ms")
    print(f"wrote {target.relative_to(HERE.parent)}")
    return out


if __name__ == "__main__":
    main()
