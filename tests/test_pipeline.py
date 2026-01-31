import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mas.routing import MAX_REVISIONS, review_route


def simulate(agents, state):
    # mirrors the graph wiring without spinning up langgraph/ollama:
    # research -> analysis -> writer -> review -> (revise loop | done)
    state.update(agents["research"](state))
    state.update(agents["analysis"](state))
    while True:
        state.update(agents["writer"](state))
        state.update(agents["review"](state))
        if review_route(state) == "done":
            break
    return state


def _agents(approve):
    return {
        "research": lambda s: {"findings": "f"},
        "analysis": lambda s: {"insights": "i"},
        "writer": lambda s: {"draft": "d", "revisions": s.get("revisions", 0) + 1},
        "review": lambda s: {"approved": approve},
    }


def test_pipeline_runs_to_completion():
    out = simulate(_agents(approve=True), {"task": "x"})
    assert out["draft"] == "d"
    assert out["approved"] is True


def test_pipeline_stops_at_revision_cap():
    # reviewer never approves - the loop must still terminate at the cap
    out = simulate(_agents(approve=False), {"task": "x"})
    assert out["revisions"] == MAX_REVISIONS
