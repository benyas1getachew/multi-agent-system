# dropped langchain's AgentExecutor - too rigid for passing context between
# agents, and the react prompt fought me on structured handoff. agents are now
# plain callables that take the shared state and return an update, so they slot
# into a langgraph StateGraph cleanly.
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

DEFAULT_MODEL = "mistral"


class BaseAgent:
    def __init__(self, name, system_prompt, model=DEFAULT_MODEL, temperature=0.0):
        self.name = name
        self.system_prompt = system_prompt
        self.llm = ChatOllama(model=model, temperature=temperature)

    def _messages(self, task):
        return [SystemMessage(self.system_prompt), HumanMessage(task)]

    def ask(self, task):
        resp = self.llm.invoke(self._messages(task))
        return resp.content

    # node entry point for the graph. subclasses override with their own logic.
    def __call__(self, state):
        raise NotImplementedError(f"{self.name} has no node implementation")
