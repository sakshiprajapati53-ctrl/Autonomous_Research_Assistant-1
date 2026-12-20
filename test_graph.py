from agents.graph import graph
if __name__ == "__main__":
    topic = "Applications of artificial intelligence in healthcare"

    initial_state = {
        "topic": topic,
        "context": "",
        "documents": [],
        "draft": "",
        "feedback": "",
        "final_report": "",
        "citations": [],
        "error": "",
        "research_plan": "",
        "search_queries": [],
        "research_objectives": [],
        "web_results": [],
        "academic_results": [],
        "evidence": "",
        "source_evaluation": "",
        "research_gaps": [],
        "needs_more_research": False,
        "gap_analysis": "",
        "iteration": 0,
        "citation_mapping": {},
    }
    print("Starting research graph...")

    try:
        result = graph.invoke(
            initial_state,
            config={"recursion_limit": 100},
        )

        print("\n--- GRAPH FINISHED ----")
        print("Topic:", result.get("topic"))
        print("Research iterations:", result.get("iteration"))
        print("Final report length:", len(result.get("final_report", "")))
        print("\n---- FINAL REPORT ----")
        print(result.get("final_report", "No final report returned."))

    except Exception as exc:
        print("\n----- GRAPH FAILED ----")
        print(type(exc).__name__, str(exc))
        raise