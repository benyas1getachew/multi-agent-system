import logging

from mas.base_agent import BaseAgent
from mas.tools import kb, web  # noqa: F401  imported for tool registration
from mas.tools.base import registry
from mas.tools.runtime import ToolRunner

log = logging.getLogger(__name__)

RESEARCH_PROMPT = """you are a research agent working on data engineering topics.
gather concrete facts using the web_search and kb_query tools. prefer primary
sources, keep urls when you have them, and don't make things up."""


class ResearchAgent(BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("research", RESEARCH_PROMPT, model=model)
        tools = [registry["web_search"], registry["kb_query"]]
        self.runner = ToolRunner(self.llm, tools=tools)

    def __call__(self, state):
        topic = state["task"]
        log.info("research agent starting on %s", topic)
        findings = self.runner.run(f"research this topic and summarize: {topic}")
        return {"findings": findings}
