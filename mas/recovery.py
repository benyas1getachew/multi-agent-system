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
