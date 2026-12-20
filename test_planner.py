from agents.planner_agent import planner_agent
state = {
    "query": "Impact of AI in space research",
    "iteration": 0,
    "status": "started",
}

result = planner_agent(state)

print("\nRESEARCH PLAN:")
for item in result["research_plan"]:
    print("-", item)

print("\nSEARCH QUERIES:")
for query in result["search_queries"]:
    print("-", query)

print("\nSTATUS:")
print(result["status"])