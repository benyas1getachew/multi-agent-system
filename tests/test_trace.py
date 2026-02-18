from mas.trace import Trace, est_tokens, instrument


def test_est_tokens_rough():
    assert est_tokens("") == 1
    assert est_tokens("a" * 40) == 10


def test_instrument_records_a_step():
    class Fake:
        name = "writer"

        def __call__(self, state):
            return {"draft": "some report text here"}

    tr = Trace()
    node = instrument(Fake(), tr)
    out = node({"task": "iceberg"})
    assert out["draft"].startswith("some")
    assert len(tr.steps) == 1
    step = tr.steps[0]
    assert step.agent == "writer"
    assert step.ms >= 0
    assert step.tokens_out >= 1


def test_totals_sum_across_steps():
    tr = Trace()
    tr.record("a", 10.0, 5, 7)
    tr.record("b", 5.0, 3, 2)
    t = tr.totals()
    assert t["ms"] == 15.0
    assert t["tokens_in"] == 8
    assert t["tokens_out"] == 9
