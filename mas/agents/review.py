from mas.base_agent import BaseAgent
from mas.obs import get_logger

log = get_logger(__name__)

REVIEW_PROMPT = """reviewer. check the report for vague claims, missing
references, and factual gaps. if solid, start your reply with APPROVE.
otherwise list what needs fixing."""

# model almost never says the literal word "approve", so match a few phrasings.
_APPROVE_HINTS = ("approve", "lgtm", "looks good", "no changes")


def _is_approval(text):
    low = text.lower()
    return any(h in low for h in _APPROVE_HINTS)


class ReviewAgent(BaseAgent):
    def __init__(self, model="mistral"):
        super().__init__("review", REVIEW_PROMPT, model=model)

    def __call__(self, state):
        draft = state.get("draft", "")
        verdict = self.ask(f"report:\n{draft}\n\nreview it now.")
        approved = _is_approval(verdict)
        log.info("review_verdict", agent="review", approved=approved)
        return {"review": verdict, "approved": approved}
