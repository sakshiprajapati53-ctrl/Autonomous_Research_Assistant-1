def router(state):

    message = state["messages"][-1].content

    # Simple version
    if any(word in message.lower() for word in [
        "research",
        "report",
        "deep research",
        "detailed analysis",
        "compare",
        "if user "
    ]):
        return "research"

    return "chat"