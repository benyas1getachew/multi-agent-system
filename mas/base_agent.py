# dropped langchain's AgentExecutor - too rigid for passing context between
# agents, and the react prompt fought me on structured handoff. agents are now
# plain callables that take the shared state and return an update, so they slot
# into a langgraph StateGraph cleanly.
import os

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_ollama import ChatOllama

from mas.memory import SlidingWindowMemory

DEFAULT_MODEL = "mistral"


class BaseAgent:
    def __init__(self, name, system_prompt, model=DEFAULT_MODEL, temperature=0.0):
        self.name = name
        self.system_prompt = system_prompt
        # OLLAMA_HOST lets docker-compose point us at the ollama service instead
        # of localhost. ChatOllama defaults to localhost when base_url is None.
        host = os.getenv("OLLAMA_HOST")
        self.llm = ChatOllama(model=model, temperature=temperature, base_url=host)
        self.memory = SlidingWindowMemory()

    def _messages(self, task):
        msgs = [SystemMessage(self.system_prompt)]
        for role, content in self.memory.history():
            msgs.append(HumanMessage(content) if role == "user" else AIMessage(content))
        msgs.append(HumanMessage(task))
        return msgs

    def ask(self, task):
        resp = self.llm.invoke(self._messages(task))
        self.memory.add("user", task)
        self.memory.add("assistant", resp.content)
        return resp.content

    # node entry point for the graph. subclasses override with their own logic.
    def __call__(self, state):
        raise NotImplementedError(f"{self.name} has no node implementation")
