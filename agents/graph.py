from langgraph.graph import StateGraph, START, END
from agents.state import ResearchState
from agents.planner_agent import planner_agent
from agents.retriever_node import retriever_node
from agents.research_agent import research_agent
from agents.critic_agent import critic_agent
from agents.citation_agent import citation_agent
from agents.writer_agent import writer_agent
from agents.web_research_agent import web_research_agent
from agents.academic_research_agent import academic_research_agent
from agents.evidence_agent import evidence_agent
from agents.source_evaluator import source_evaluator
from agents.gap_agent import gap_agent
builder = StateGraph(ResearchState) # create workflow using shared state

# Add Nodes
builder.add_node("planner", planner_agent)
builder.add_node("retriever", retriever_node)
builder.add_node("research", research_agent)
builder.add_node("web_research_agent", web_research_agent)
builder.add_node("academic_research",academic_research_agent)
builder.add_node("evidence",evidence_agent)
builder.add_node("source_evaluator",source_evaluator)
builder.add_node("critic", critic_agent)
builder.add_node("gap",gap_agent)
builder.add_node("citation", citation_agent)
builder.add_node("writer", writer_agent)

# Connect Nodes

builder.add_edge(START, "planner")
builder.add_edge("planner", "retriever")
builder.add_edge("retriever", "web_research_agent")
builder.add_edge("web_research_agent", "academic_research")
builder.add_edge("academic_research","evidence")
builder.add_edge("evidence","source_evaluator")
builder.add_edge("source_evaluator","research")
builder.add_edge("research","critic")
builder.add_edge("critic","gap")

# Conditional Routing
MAX_ITERATIONS = 3

def route_after_critic(state: ResearchState):
    if state.get("needs_more_research", False):
        if state.get("iteration", 0) < MAX_ITERATIONS:
            return "retriever"

    return "citation"

def route_after_gap(state: ResearchState):
    needs_more_research = state.get("needs_more_research", False)
    iteration = state.get("iteration", 0)

    # Allow at most 3 additional research rounds.
    if needs_more_research and iteration <= MAX_ITERATIONS:
        print(f"[GRAPH] Additional research round {iteration + 1}")
        return "retriever"

    print("[GRAPH] Moving to citation and report writing")
    return "citation"

builder.add_conditional_edges(
    "gap",
    route_after_gap,
    {
        "retriever": "retriever",
        "citation": "citation",
    }
)
builder.add_edge("citation", "writer")
builder.add_edge("writer", END)
graph = builder.compile()