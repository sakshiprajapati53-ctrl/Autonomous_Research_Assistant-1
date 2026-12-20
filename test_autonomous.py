from agents.graph import graph

initial_state = {
   # Topic
    "topic": "Generative AI in Space Technology",
    # Existing RAG fields
    "context": "",
    "documents": [],
    "draft": "",
    "feedback": "",
    "final_report": "",
    "citations": [],
    "error": None,
    # Planner
    "research_plan": [],
    "search_queries": [],
    "research_objectives": [],
    # External Research
    "web_results": [],
    "academic_results": [],
    # Evidence
    "evidence": "",
    "source_evaluation": "",
    # Autonomous Research
    "research_gaps": [],
    "needs_more_research": False,
    "gap_analysis": "",
    "iteration": 0,
    # Citation
    "citation_mapping": "",

    # Workflow
    "status": ""
}

print("   AUTONOMOUS RESEARCH ASSISTANT")
print("Topic:")
print(initial_state["topic"])
print("\nStarting research...\n")

try:

    result = graph.invoke(initial_state)
    print("          RESEARCH COMPLETED")

    print("\nIteration:")
    print(
        result.get(
            "iteration",
            "N/A"
        )
    )
    print("\nResearch Gaps:")
    print(
        result.get(
            "research_gaps",
            []
        )
    )
    print("\nNeeds More Research:")
    print(
        result.get(
            "needs_more_research",
            False
        )
    )
    print("          FINAL REPORT")
    print(
        result.get(
            "final_report",
            "No final report generated."
        )
    )

except Exception as e:
    print("ERROR")
    print(type(e).__name__)
    print(e)