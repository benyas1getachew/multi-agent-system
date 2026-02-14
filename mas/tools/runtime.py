# native tool-calling with mistral was too flaky (kept getting empty
# tool_calls), so we prompt the model to emit a json action and parse it
# ourselves. less magic but far more reliable with local models.
import json
import re

from mas.tools.base import registry, tool_specs_json

_ACTION_RE = re.compile(r"\{.*\}", re.DOTALL)

TOOL_PROMPT = """you have these tools available:
{specs}

to use a tool, reply with ONLY a json object:
{{"tool": "<name>", "args": {{...}}}}

when you have the final answer, reply with:
{{"answer": "<text>"}}
"""


def render_prompt(task, tools=None):
    return TOOL_PROMPT.format(specs=tool_specs_json(tools)) + "\n\ntask: " + task


def parse_action(text):
    m = _ACTION_RE.search(text)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def dispatch(action):
    """run the tool named in the action. returns its result, or an error
    string the agent can read and recover from - we don't want one bad tool
    call to kill the whole run."""
    name = action.get("tool")
    if name not in registry:
        return f"error: no tool named '{name}'"
    try:
        return registry[name](**action.get("args", {}))
    except TypeError as e:
        # usually wrong/missing args from the model
        return f"error: bad arguments for {name}: {e}"
    except Exception as e:
        return f"error: {name} failed: {e}"


class ToolRunner:
    def __init__(self, llm, tools=None, max_steps=5):
        self.llm = llm
        self.tools = tools or list(registry.values())
        self.max_steps = max_steps

    def run(self, task):
        # imported here to dodge a circular import (recovery pulls in dispatch)
        from mas.recovery import call_with_retry

        prompt = render_prompt(task, self.tools)
        for _ in range(self.max_steps):
            raw = self.llm.invoke(prompt).content
            action = parse_action(raw)
            if action is None:
                return raw
            if "answer" in action:
                return action["answer"]
            result = call_with_retry(action)
            prompt += f"\n\nresult: {result}\n\nnext:"
        # ran out of steps without the model committing to an answer - say so
        # plainly instead of returning a bare None the caller has to puzzle over
        return f"error: hit max steps ({self.max_steps}) without an answer"
