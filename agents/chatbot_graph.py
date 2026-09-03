import sqlite3

from typing import TypedDict, Annotated

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.graph.message import add_messages

from langchain_core.messages import BaseMessage

from langchain_google_genai import (
    ChatGoogleGenerativeAI
)

from langgraph.checkpoint.sqlite import SqliteSaver


# =========================================================
# STATE
# =========================================================

class ChatState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]


# =========================================================
# LLM
# =========================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


# =========================================================
# CHAT NODE
# =========================================================

def chat_node(state: ChatState):

    messages = state["messages"]

    response = llm.invoke(messages)

    return {
        "messages": [response]
    }


# =========================================================
# SQLITE MEMORY
# =========================================================

conn = sqlite3.connect(
    "chatbot.db",
    check_same_thread=False
)

checkpointer = SqliteSaver(conn)

checkpointer.setup()


# =========================================================
# BUILD GRAPH
# =========================================================

builder = StateGraph(ChatState)

builder.add_node(
    "chat",
    chat_node
)

builder.add_edge(
    START,
    "chat"
)

builder.add_edge(
    "chat",
    END
)


# =========================================================
# COMPILE
# =========================================================

chatbot = builder.compile(
    checkpointer=checkpointer
)


# =========================================================
# GET ALL THREADS
# =========================================================

def retrieve_all_threads():

    all_threads = set()

    for checkpoint in checkpointer.list(None):

        thread_id = checkpoint.config[
            "configurable"
        ]["thread_id"]

        all_threads.add(thread_id)

    return list(all_threads)