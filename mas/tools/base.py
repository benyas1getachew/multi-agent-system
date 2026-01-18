import json
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Tool:
    name: str
    description: str
    # param spec we show the model so it knows the call shape.
    # {arg_name: "what it is"} - keeping it loose, not full json-schema.
    parameters: dict = field(default_factory=dict)
    func: Callable = None

    def spec(self):
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }

    def __call__(self, **kwargs):
        return self.func(**kwargs)


# global-ish registry. tools register themselves on import.
registry: dict[str, Tool] = {}


def register(tool):
    registry[tool.name] = tool
    return tool


def tool_specs_json(tools=None):
    tools = tools if tools is not None else list(registry.values())
    return json.dumps([t.spec() for t in tools], indent=2)
