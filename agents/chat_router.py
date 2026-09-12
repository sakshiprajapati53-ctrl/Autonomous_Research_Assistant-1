from typing import TypedDict, Literal, Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

from service.llm import llm


# =========================================================
# STATE
# =========================================================

class ChatRouterState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    route: str


# =========================================================
# ROUTER
# =========================================================

def chatbot_router(state: ChatRouterState) -> dict:

    messages = state["messages"]

    last_message = messages[-1].content

    prompt = f"""
You are a router for an Autonomous Research Assistant.

Classify the user's latest message into ONE of these categories:

1. "chat"
   - Normal conversation
   - General questions
   - Casual discussion

2. "research"
   - Asking about research
   - Asking about uploaded documents
   - Asking about a research report
   - Asking to generate or improve research
   - Asking about citations, papers, sources or findings

User message:
{last_message}

Return ONLY one word:
chat
or
research
"""

    response = llm.invoke(prompt)

    route = response.content.strip().lower()

    if "research" in route:
        route = "research"
    else:
        route = "chat"

    return {
        "route": route
    }