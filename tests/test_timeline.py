from mas.timeline import render
from mas.trace import Trace


def test_empty_timeline():
    assert "no steps" in render(Trace())


def test_timeline_lists_steps_in_order():
    tr = Trace()
    tr.record("research", 120.0, 10, 40)
    tr.record("analysis", 60.0, 40, 20)
    out = render(tr)
    lines = out.splitlines()
    assert lines[0].startswith("research")
    assert lines[1].startswith("analysis")
    # the slowest step (research) should have the longest bar
    assert lines[0].count("#") >= lines[1].count("#")
    assert "total" in lines[-1]
