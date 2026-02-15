import logging

from mas.base_agent import BaseAgent
from mas.recovery import RetryMixin

logger = logging.getLogger(__name__)

WRITER_PROMPT = """you are a technical writer. turn the analysis into a short
structured report. use these sections: Summary, Key Points, Tradeoffs,
References. keep it tight - an engineer should be able to skim it in a minute."""

_TASK_TMPL = "topic: {topic}\n\nanalysis:\n{insights}\n\nwrite the report."


class WriterAgent(RetryMixin, BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("writer", WRITER_PROMPT, model=model)

    def __call__(self, state):
        insights = state.get("insights", "")
        prompt = _TASK_TMPL.format(topic=state.get("task", ""), insights=insights)
        draft = self.ask_retry(prompt)
        return {"draft": draft, "revisions": state.get("revisions", 0) + 1}
