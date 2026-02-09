import time

from mas.tools.runtime import dispatch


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
