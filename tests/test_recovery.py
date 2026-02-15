from mas.tools.base import Tool, register
from mas.recovery import (
    CircuitBreaker,
    RetryMixin,
    call_with_retry,
    dispatch_with_fallback,
)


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


def test_fallback_swaps_to_secondary(monkeypatch):
    register(Tool("web_search", "primary", {"query": "q"}, lambda query: "error: down"))
    register(Tool("kb_query", "backup", {"topic": "t"}, lambda topic: f"kb:{topic}"))
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)
    out = dispatch_with_fallback({"tool": "web_search", "args": {"query": "spark"}})
    assert out == "kb:spark"


def test_circuit_opens_after_threshold(monkeypatch):
    register(Tool("dead", "always down", {}, lambda: "error: down"))
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)
    cb = CircuitBreaker(threshold=3)
    for _ in range(3):
        cb.call({"tool": "dead", "args": {}})
    assert cb.open
    # once open it short-circuits without calling the tool
    assert "circuit open" in cb.call({"tool": "dead", "args": {}})


def test_circuit_half_opens_after_cooldown(monkeypatch):
    register(Tool("recovers", "down then up", {}, lambda: "ok"))
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)
    cb = CircuitBreaker(threshold=1, cooldown=5.0)
    cb.open = True
    cb.opened_at = 100.0
    # still within cooldown -> stays open
    monkeypatch.setattr("mas.recovery.time.monotonic", lambda: 103.0)
    assert "circuit open" in cb.call({"tool": "recovers", "args": {}})
    # past cooldown -> trial call goes through and succeeds, breaker closes
    monkeypatch.setattr("mas.recovery.time.monotonic", lambda: 110.0)
    assert cb.call({"tool": "recovers", "args": {}}) == "ok"
    assert not cb.open


def test_retry_mixin_recovers(monkeypatch):
    monkeypatch.setattr("mas.recovery.time.sleep", lambda *_: None)

    class Agent(RetryMixin):
        def __init__(self):
            self.tries_left = 1

        def ask(self, task):
            if self.tries_left:
                self.tries_left -= 1
                raise RuntimeError("model hiccup")
            return "done"

    assert Agent().ask_retry("hi") == "done"
