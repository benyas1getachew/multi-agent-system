import logging

from mas.base_agent import BaseAgent
from mas.recovery import RetryMixin

log = logging.getLogger(__name__)

ANALYSIS_PROMPT = """analysis agent. given raw research findings, pull out the
key insights: what matters, the tradeoffs, and any gaps. terse and concrete."""


class AnalysisAgent(RetryMixin, BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("analysis", ANALYSIS_PROMPT, model=model)

    def __call__(self, state):
        findings = state.get("findings", "")
        if not findings:
            log.warning("analysis agent got no findings")
        insights = self.ask_retry(f"findings:\n{findings}\n\nextract the key insights.")
        return {"insights": insights}
