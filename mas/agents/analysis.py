import logging

from mas.base_agent import BaseAgent

log = logging.getLogger(__name__)

ANALYSIS_PROMPT = """you are an analysis agent. you are given raw research
findings on a data engineering topic. pull out the key insights - what actually
matters, the tradeoffs involved, and any gaps in the research. be terse and
concrete, no filler."""


class AnalysisAgent(BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("analysis", ANALYSIS_PROMPT, model=model)

    def __call__(self, state):
        findings = state.get("findings", "")
        if not findings:
            log.warning("analysis agent got no findings")
        insights = self.ask(f"findings:\n{findings}\n\nextract the key insights.")
        return {"insights": insights}
