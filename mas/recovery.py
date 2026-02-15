import time

from mas.tools.runtime import dispatch

# if the primary tool keeps erroring, swap to a cheaper/offline equivalent.
# web search is the flaky one (network, rate limits) so it falls back to the
# local kb.
FALLBACKS = {"web_search": "kb_query"}


def _is_error(result):
    return isinstance(result, str) and result.startswith("error:")


def call_with_retry(action, tries=3, base=0.4):
    """run a tool action, retrying on error with exponential backoff. dispatch
    returns error strings rather than raising, so we sniff the prefix instead
    of catching."""
    result = dispatch(action)
    attempt = 1
    while _is_error(result) and attempt < tries:
        time.sleep(base * (2 ** (attempt - 1)))
        result = dispatch(action)
        attempt += 1
    return result


def dispatch_with_fallback(action):
    """try the action; if it still errors after retries and a fallback tool is
    registered for it, run that instead."""
    result = call_with_retry(action)
    if not _is_error(result):
        return result
    alt = FALLBACKS.get(action.get("tool"))
    if not alt:
        return result
    # reuse whatever single arg the model passed - web_search/kb_query both
    # take one string, just under different keys
    args = action.get("args", {})
    val = next(iter(args.values()), "")
    return dispatch({"tool": alt, "args": {"topic": val}})


class RetryMixin:
    """mixin for agents whose llm call is worth retrying. unlike call_with_retry
    (which sniffs error strings off dispatch) this catches real exceptions from
    the model client."""

    retry_tries = 2
    retry_base = 0.5

    def ask_retry(self, task):
        last = None
        for i in range(self.retry_tries):
            try:
                return self.ask(task)
            except Exception as e:
                last = e
                time.sleep(self.retry_base * (2 ** i))
        raise last


class CircuitBreaker:
    """stop hammering a tool that keeps failing. after `threshold` consecutive
    failures the breaker opens and short-circuits further calls."""

    def __init__(self, threshold=3, cooldown=30.0):
        self.threshold = threshold
        self.cooldown = cooldown
        self.fails = 0
        self.open = False
        self.opened_at = None

    def call(self, action):
        # once the cooldown has passed let a single trial through (half-open);
        # if it works we close again, if not we stay open and reset the clock.
        if self.open:
            if time.monotonic() - self.opened_at < self.cooldown:
                return f"error: circuit open for {action.get('tool')}"
            self.open = False
        result = call_with_retry(action)
        if _is_error(result):
            self.fails += 1
            if self.fails >= self.threshold:
                self.open = True
                self.opened_at = time.monotonic()
        else:
            self.fails = 0
        return result
