import logging
import time
from dataclasses import dataclass

log = logging.getLogger(__name__)


@dataclass
class StepRecord:
    agent: str
    ms: float
    tokens_in: int
    tokens_out: int


def est_tokens(text):
    # ollama's chat api doesn't hand back token counts consistently, so we
    # approximate at ~4 chars/token. fine for relative cost between agents.
    return max(1, len(text or "") // 4)


def _state_chars(state):
    return " ".join(str(v) for v in state.values() if isinstance(v, str))


class Trace:
    def __init__(self):
        self.steps = []

    def record(self, agent, ms, tokens_in, tokens_out):
        rec = StepRecord(agent, round(ms, 1), tokens_in, tokens_out)
        self.steps.append(rec)
        log.info("agent %s took %.1fms (out=%d tok)", agent, rec.ms, tokens_out)
        return rec

    def totals(self):
        return {
            "ms": round(sum(s.ms for s in self.steps), 1),
            "tokens_in": sum(s.tokens_in for s in self.steps),
            "tokens_out": sum(s.tokens_out for s in self.steps),
        }


def instrument(agent, trace, on_step=None):
    """wrap a graph node so each call is timed and its rough token cost lands
    in the trace. the node contract (state in, dict update out) is unchanged.
    on_step, if given, is called with the agent name after it finishes - used
    to push live progress to the websocket."""
    name = getattr(agent, "name", agent.__class__.__name__)

    def node(state):
        tin = est_tokens(_state_chars(state))
        start = time.perf_counter()
        update = agent(state)
        ms = (time.perf_counter() - start) * 1000
        tout = est_tokens(_state_chars(update))
        trace.record(name, ms, tin, tout)
        if on_step:
            on_step(name)
        return update

    return node
