from agents.graph import graph

result = graph.invoke(
    {
        "topic": "Artificial Intelligence in Space Industry"
    }
)

print(result["final_report"])
print(result["citations"])