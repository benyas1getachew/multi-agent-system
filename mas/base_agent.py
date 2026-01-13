# first pass at a base agent. using langchain's AgentExecutor for now,
# react-style. want to see if the prebuilt executor is enough before
# rolling anything custom.
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_ollama import ChatOllama

DEFAULT_MODEL = "mistral"


class BaseAgent:
    def __init__(self, name, system_prompt, tools=None, model=DEFAULT_MODEL):
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools or []
        self.llm = ChatOllama(model=model, temperature=0)
        self._executor = None

    def _build(self):
        prompt = PromptTemplate.from_template(
            self.system_prompt + "\n\nquestion: {input}\n\n{agent_scratchpad}"
        )
        agent = create_react_agent(self.llm, self.tools, prompt)
        self._executor = AgentExecutor(
            agent=agent, tools=self.tools, verbose=True, max_iterations=6
        )

    def run(self, task):
        if self._executor is None:
            self._build()
        resp = self._executor.invoke({"input": task})
        return resp["output"]
