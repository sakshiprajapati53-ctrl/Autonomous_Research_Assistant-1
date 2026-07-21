from langgraph.graph import StateGraph, START, END
from agents.state import ResearchState
from agents.retriever_node import retriever_node
from agents.research_agent import research_agent
from agents.critic_agent import critic_agent
from agents.writer_agent import writer_agent

builder = StateGraph(ResearchState)

# Add Nodes
builder.add_node("retriever", retriever_node)
builder.add_node("research", research_agent)
builder.add_node("critic", critic_agent)
builder.add_node("writer", writer_agent)

# Connect Nodes
builder.add_edge(START, "retriever")
builder.add_edge("retriever", "research")
builder.add_edge("research", "critic")
builder.add_edge("critic", "writer")
builder.add_edge("writer", END)

graph = builder.compile()