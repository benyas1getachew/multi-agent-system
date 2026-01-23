from duckduckgo_search import DDGS

from mas.tools.base import Tool, register


def web_search(query, max_results=5):
    with DDGS() as ddgs:
        hits = list(ddgs.text(query, max_results=max_results))
    out = []
    for h in hits:
        out.append({"title": h["title"], "snippet": h["body"], "url": h["href"]})
    return out


register(
    Tool(
        name="web_search",
        description="search the web for a query, returns title/snippet/url",
        parameters={"query": "search string", "max_results": "how many results, default 5"},
        func=web_search,
    )
)
