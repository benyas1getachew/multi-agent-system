from langgraph.graph import END, StateGraph

from mas.agents.analysis import AnalysisAgent
from mas.agents.research import ResearchAgent
from mas.agents.review import ReviewAgent
from mas.agents.writer import WriterAgent
from mas.routing import review_route
from mas.state import PipelineState
from mas.trace import instrument


def build_graph(model="mistral", trace=None, on_step=None):
    g = StateGraph(PipelineState)
    nodes = {
        "research": ResearchAgent(model),
        "analysis": AnalysisAgent(model),
        "writer": WriterAgent(model),
        "review": ReviewAgent(model),
    }
    for name, agent in nodes.items():
        wrapped = instrument(agent, trace, on_step) if trace else agent
        g.add_node(name, wrapped)

    g.set_entry_point("research")
    g.add_edge("research", "analysis")
    g.add_edge("analysis", "writer")
    g.add_edge("writer", "review")

    g.add_conditional_edges(
        "review", review_route, {"revise": "writer", "done": END}
    )
    return g.compile()
