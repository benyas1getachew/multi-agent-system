from benchmarks.compare import compare
from benchmarks.loader import by_category, load
from benchmarks.run import detect_topics, score


def test_loads_15_scenarios():
    rows = load()
    assert len(rows) == 15
    assert all("task" in r and "category" in r for r in rows)


def test_three_categories():
    cats = by_category()
    assert set(cats) == {"simple", "complex", "edge"}
    assert len(cats["simple"]) == 5
    assert len(cats["edge"]) == 5


def test_detect_topics_picks_known_kb_topics():
    assert detect_topics("how does kafka exactly-once work") == ["kafka"]
    assert detect_topics("nothing relevant here") == []


def test_score_requires_all_terms():
    assert score("shuffle moves data across the network", ["shuffle"])
    assert not score("shuffle only", ["shuffle", "partition"])
    # empty expectation = adversarial/edge, counts as handled
    assert score("anything", [])


def test_compare_table_has_both_systems():
    fake = {
        "systems": {
            "single": {
                "summary": {"accuracy": 0.5, "avg_ms": 1.0},
                "scenarios": [
                    {"category": "simple", "passed": True},
                    {"category": "complex", "passed": False},
                ],
            },
            "multi": {
                "summary": {"accuracy": 1.0, "avg_ms": 2.0},
                "scenarios": [
                    {"category": "simple", "passed": True},
                    {"category": "complex", "passed": True},
                ],
            },
        }
    }
    table = compare(fake)
    assert table["multi"]["complex"] == 1.0
    assert table["single"]["complex"] == 0.0
    assert table["multi"]["overall"] >= table["single"]["overall"]
