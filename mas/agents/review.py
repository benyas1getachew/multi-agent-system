import logging

from mas.base_agent import BaseAgent

log = logging.getLogger(__name__)

REVIEW_PROMPT = """you are a reviewer. read the report and check for: vague
claims, missing references, factual gaps, and sections that don't actually say
anything. if it's solid, start your reply with APPROVE. otherwise list exactly
what needs fixing."""


class ReviewAgent(BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("review", REVIEW_PROMPT, model=model)

    def __call__(self, state):
        draft = state.get("draft", "")
        verdict = self.ask(f"report:\n{draft}\n\nreview it now.")
        approved = "approve" in verdict.lower()
        if not approved:
            log.info("review requested a revision")
        return {"review": verdict, "approved": approved}
