# first cut at letting agents call tools. trying ollama mistral's native
# tool-calling through langchain's bind_tools. mostly works but i keep getting
# back empty tool_calls maybe half the time - leaving this wip while i dig.
from langchain_core.tools import StructuredTool

from mas.tools.base import registry


def as_lc_tools(tools=None):
    tools = tools or list(registry.values())
    out = []
    for t in tools:
        out.append(
            StructuredTool.from_function(
                func=t.func, name=t.name, description=t.description
            )
        )
    return out


class ToolRunner:
    def __init__(self, llm, tools=None):
        self.tools = tools or list(registry.values())
        self.bound = llm.bind_tools(as_lc_tools(self.tools))

    def run(self, task):
        resp = self.bound.invoke(task)
        results = []
        for call in resp.tool_calls:  # often empty with mistral
            t = registry[call["name"]]
            results.append(t(**call["args"]))
        return results
