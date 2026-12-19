from langgraph.graph import StateGraph, START, END

from app.agents.state import LeadEnrichmentState
from app.agents.nodes import (
    crawl_node,
    extraction_node,
    intelligence_node
)

def route_after_crawl(state: LeadEnrichmentState):
    if state.get("status") == "failed":
        return END
    return "extraction"

def route_after_extraction(state: LeadEnrichmentState):
    if state.get("status") == "failed":
        return END
    return "intelligence"

def build_graph():
    workflow = StateGraph(LeadEnrichmentState)

    workflow.add_node("crawl", crawl_node)
    workflow.add_node("extraction", extraction_node)
    workflow.add_node("intelligence", intelligence_node)

    workflow.add_edge(START, "crawl")

    workflow.add_conditional_edges(
        "crawl",
        route_after_crawl,
        {
            "extraction": "extraction",
            END: END
        }
    )

    workflow.add_conditional_edges(
        "extraction",
        route_after_extraction,
        {
            "intelligence": "intelligence",
            END: END
        }
    )

    workflow.add_edge("intelligence", END)

    return workflow.compile()

lead_enrichment_graph = build_graph()
