import functools
import threading
import time


class RateLimiter:
    """min-interval limiter, one per external service. not a token bucket, just
    enough to stop us hammering an endpoint back-to-back."""

    def __init__(self, min_interval=1.0):
        self.min_interval = min_interval
        self._last = 0.0
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            gap = self.min_interval - (time.monotonic() - self._last)
            if gap > 0:
                time.sleep(gap)
            self._last = time.monotonic()


def with_retry(tries=3, base=0.5):
    def deco(fn):
        @functools.wraps(fn)
        def wrapped(*args, **kwargs):
            err = None
            for i in range(tries):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    err = e
                    time.sleep(base * (2**i))
            raise err

        return wrapped

    return deco
