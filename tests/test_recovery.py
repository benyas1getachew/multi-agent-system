from mas.tools.base import Tool, register
from mas.recovery import call_with_retry


def test_retry_eventually_succeeds(monkeypatch):
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            return "error: flaky failed"
        return "ok"

    register(Tool("flaky", "fails twice then works", {}, flaky))
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)
    out = call_with_retry({"tool": "flaky", "args": {}}, tries=3)
    assert out == "ok"
    assert calls["n"] == 3


def test_retry_gives_up_and_returns_error(monkeypatch):
    register(Tool("always_bad", "never works", {}, lambda: "error: nope"))
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)
    out = call_with_retry({"tool": "always_bad", "args": {}}, tries=3)
    assert out.startswith("error:")
