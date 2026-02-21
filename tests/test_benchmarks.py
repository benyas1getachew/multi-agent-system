from benchmarks.loader import by_category, load


def test_loads_15_scenarios():
    rows = load()
    assert len(rows) == 15
    assert all("task" in r and "category" in r for r in rows)


def test_three_categories():
    cats = by_category()
    assert set(cats) == {"simple", "complex", "edge"}
    assert len(cats["simple"]) == 5
    assert len(cats["edge"]) == 5
