from langgraph.graph import END, StateGraph

from mas.agents.analysis import AnalysisAgent
from mas.agents.research import ResearchAgent
from mas.agents.review import ReviewAgent
from mas.agents.writer import WriterAgent
from mas.routing import review_route
from mas.state import PipelineState


def build_graph(model="mistral"):
    g = StateGraph(PipelineState)
    g.add_node("research", ResearchAgent(model))
    g.add_node("analysis", AnalysisAgent(model))
    g.add_node("writer", WriterAgent(model))
    g.add_node("review", ReviewAgent(model))

    g.set_entry_point("research")
    g.add_edge("research", "analysis")
    g.add_edge("analysis", "writer")
    g.add_edge("writer", "review")

    g.add_conditional_edges(
        "review", review_route, {"revise": "writer", "done": END}
    )
    return g.compile()
