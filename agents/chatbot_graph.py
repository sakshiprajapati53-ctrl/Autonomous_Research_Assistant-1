import sqlite3
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from service.llm import llm

# ============================================================
# STATE
# ============================================================

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    route: str
    research_report: str


# ============================================================
# ROUTER
# ============================================================

def chatbot_router(state: ChatState):

    messages = state["messages"]

    if not messages:
        return {"route": "chat"}

    last_message = messages[-1].content

    prompt = f"""
You are a router for an Autonomous Research Assistant.

Classify the user's latest message into ONE category.

CATEGORY 1: chat
Use "chat" for:
- Casual conversation
- General questions
- Greetings
- Questions unrelated to research

CATEGORY 2: research
Use "research" for:
- Questions about the research report
- Questions about findings
- Questions about conclusions
- Questions about methodology
- Questions about citations
- Questions about sources
- Questions asking to explain the research
- Questions asking for recommendations based on the research

User message:
{last_message}

Return ONLY:
chat

or

research
"""

    response = llm.invoke(prompt)

    route = response.content.strip().lower()

    if "research" in route:
        return {"route": "research"}

    return {"route": "chat"}


# ============================================================
# NORMAL CHAT NODE
# ============================================================

def chat_node(state: ChatState):

    messages = state["messages"]

    response = llm.invoke(messages)

    return {
        "messages": [response]
    }


# ============================================================
# RESEARCH CHAT NODE
# ============================================================

def research_chat_node(state: ChatState):

    messages = state["messages"]

    research_report = state.get("research_report", "")

    # Get latest user question
    user_question = messages[-1].content

    prompt = f"""
You are ResearchAI, an intelligent research assistant.

The user has generated the following research report:

================ RESEARCH REPORT ================

{research_report}

================ END OF REPORT ==================

Now answer the user's question.

User question:
{user_question}

IMPORTANT RULES:

1. If the question is about the research report,
   answer using the report provided above.

2. Do NOT invent findings, statistics, citations,
   or conclusions that are not present in the report.

3. If the answer is not available in the report,
   clearly say that the information is not available
   in the current research report.

4. Explain difficult research concepts in simple language.

5. If the user asks about the conclusion,
   explain the conclusion from the report.

6. If the user asks about findings,
   explain the relevant findings from the report.

7. If the user asks for practical recommendations,
   provide them based on the report when possible.

Give a clear and useful answer.
"""

    response = llm.invoke(prompt)

    return {
        "messages": [response]
    }


# ============================================================
# ROUTING FUNCTION
# ============================================================

def route_chat(state: ChatState):

    if state["route"] == "research":
        return "research"

    return "chat"


# ============================================================
# SQLITE MEMORY
# ============================================================

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)

checkpointer = SqliteSaver(conn)

checkpointer.setup()


# ============================================================
# BUILD GRAPH
# ============================================================

builder = StateGraph(ChatState)

builder.add_node(
    "router",
    chatbot_router
)

builder.add_node(
    "chat",
    chat_node
)

builder.add_node(
    "research",
    research_chat_node
)


# START
builder.add_edge(
    START,
    "router"
)


# ROUTER → CHAT / RESEARCH
builder.add_conditional_edges(
    "router",
    route_chat,
    {
        "chat": "chat",
        "research": "research"
    }
)


# END
builder.add_edge(
    "chat",
    END
)

builder.add_edge(
    "research",
    END
)


# ============================================================
# COMPILE
# ============================================================

chatbot = builder.compile(
    checkpointer=checkpointer
)


# ============================================================
# GET ALL THREADS
# ============================================================

def retrieve_all_threads():

    all_threads = set()

    for checkpoint in checkpointer.list(None):

        thread_id = checkpoint.config[
            "configurable"
        ]["thread_id"]

        all_threads.add(thread_id)

    return list(all_threads)