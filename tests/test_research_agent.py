import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mas.tools.base import Tool, register, registry
from mas.tools.runtime import ToolRunner, parse_action


class FakeLLM:
    """canned responses so we can drive the tool loop without ollama running."""

    def __init__(self, script):
        self.script = list(script)
        self.calls = 0

    def invoke(self, prompt):
        out = self.script[self.calls]
        self.calls += 1
        return type("Msg", (), {"content": out})()


def setup_module(module):
    register(
        Tool(
            name="lookup",
            description="fake lookup tool for tests",
            parameters={"q": "query"},
            func=lambda q: f"result for {q}",
        )
    )


def test_parse_action_handles_garbage():
    assert parse_action("no json in here at all") is None
    assert parse_action('{"tool": "x", "args": {}}')["tool"] == "x"


def test_research_multi_step():
    # model calls a tool first, then answers using the tool result
    llm = FakeLLM(
        [
            '{"tool": "lookup", "args": {"q": "spark"}}',
            '{"answer": "spark is a distributed compute engine"}',
        ]
    )
    runner = ToolRunner(llm, tools=[registry["lookup"]])
    out = runner.run("what is spark")
    assert "spark" in out
    assert llm.calls == 2, "expected one tool step and one answer step"


def test_bad_tool_name_does_not_crash():
    llm = FakeLLM(['{"tool": "nope", "args": {}}', '{"answer": "done"}'])
    runner = ToolRunner(llm, tools=[registry["lookup"]])
    assert runner.run("x") == "done"
