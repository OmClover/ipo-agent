from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.agents.ipo_agents import discovery_node, analysis_node


class IPOState(TypedDict, total=False):
    ipos: list[dict]
    uncertain_items: list[str]
    discovery_searches: int
    analysed_ipos: list[dict]
    analysis_failures: list[dict]


def build_graph():
    graph = StateGraph(IPOState)
    graph.add_node("discover", discovery_node)
    graph.add_node("analyse", analysis_node)
    graph.add_edge(START, "discover")
    graph.add_edge("discover", "analyse")
    graph.add_edge("analyse", END)
    return graph.compile()


ipo_graph = build_graph()
