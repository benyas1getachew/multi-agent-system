import random
import time
from itertools import cycle

from duckduckgo_search import DDGS

from mas.tools.base import Tool, register

# ddg started returning 202s after a handful of quick searches. rotate the
# user agent and back off between retries instead of hammering it.
_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:122.0) Gecko/20100101 Firefox/122.0",
]
_ua_pool = cycle(_USER_AGENTS)


def web_search(query, max_results=5, retries=3):
    last_err = None
    for attempt in range(retries):
        try:
            with DDGS(headers={"User-Agent": next(_ua_pool)}) as ddgs:
                hits = list(ddgs.text(query, max_results=max_results))
            return [
                {"title": h["title"], "snippet": h["body"], "url": h["href"]}
                for h in hits
            ]
        except Exception as e:
            last_err = e
            time.sleep((2**attempt) + random.random())
    raise RuntimeError(f"web_search gave up after {retries} tries: {last_err}")


register(
    Tool(
        name="web_search",
        description="search the web for a query, returns title/snippet/url",
        parameters={"query": "search string", "max_results": "how many results, default 5"},
        func=web_search,
    )
)
