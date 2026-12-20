#Don't immediately connect an LLM.
#First we're testing the architecture.
from typing import Dict, Any
from agents.state import ResearchState
from service.llm import invoke_llm


def planner_agent(state: ResearchState) -> Dict[str, Any]:
    topic = state.get("topic", "")

    # Use the multi-LLM router
    # Planner is currently routed to Gemini
    prompt = f"""
You are an expert research planning agent
in an autonomous multi-agent research system.

Your task is to create a structured research plan
for the following topic:

Research Topic:
{topic}

Create a research plan that covers:

1. Background and fundamentals
2. Major applications
3. Benefits and advantages
4. Limitations and challenges
5. Recent research and developments
6. Future trends and opportunities

Also create:

- Research objectives
- Search queries that can be used for:
  * Web research
  * Academic research
  * PDF/vector database research

Rules:

1. Keep the research focused on the given topic.
2. Do not invent specific research findings.
3. Search queries should be clear and useful.
4. Avoid unnecessary duplicate queries.
5. Queries should cover different aspects of the topic.
6. Do not answer the research question.
7. Only create the research plan.

Return EXACTLY in this format:

RESEARCH_PLAN:
- <research step 1>
- <research step 2>
- <research step 3>
- <research step 4>
- <research step 5>
- <research step 6>

RESEARCH_OBJECTIVES:
- <objective 1>
- <objective 2>
- <objective 3>
- <objective 4>

SEARCH_QUERIES:
- <query 1>
- <query 2>
- <query 3>
- <query 4>
- <query 5>
- <query 6>
"""

    # Multi-LLM router
    response = invoke_llm("planner",prompt)
    result = response.content

    # Parse Research Plan
    research_plan = []
    if "RESEARCH_PLAN:" in result:
        plan_section = result.split("RESEARCH_PLAN:",1)[1]

        if "RESEARCH_OBJECTIVES:" in plan_section:
            plan_section = plan_section.split("RESEARCH_OBJECTIVES:",1)[0]

        for line in plan_section.splitlines():
            line = line.strip()
            if line.startswith("-"):
                item = line[1:].strip()
                if item:
                    research_plan.append(item)

    # Parse Research Objectives
    research_objectives = []
    if "RESEARCH_OBJECTIVES:" in result:
        objectives_section = result.split("RESEARCH_OBJECTIVES:",1)[1]
        if "SEARCH_QUERIES:" in objectives_section:
            objectives_section = objectives_section.split("SEARCH_QUERIES:",1)[0]

        for line in objectives_section.splitlines():
            line = line.strip()
            if line.startswith("-"):
                objective = line[1:].strip()
                if objective:
                    research_objectives.append(objective)

    # Parse Search Queries

    search_queries = []
    if "SEARCH_QUERIES:" in result:
        queries_section = result.split("SEARCH_QUERIES:",1)[1]

        for line in queries_section.splitlines():
            line = line.strip()
            if line.startswith("-"):
                query = line[1:].strip()
                if query:
                    search_queries.append(query)

    # Safety fallback

    if not research_plan:
        research_plan = [
            f"Understand the background and fundamentals of {topic}",
            f"Identify major applications of {topic}",
            f"Analyze benefits and advantages of {topic}",
            f"Analyze limitations and challenges of {topic}",
            f"Study recent research related to {topic}",
            f"Identify future trends related to {topic}",
        ]

    if not research_objectives:
        research_objectives = [
            f"Build a strong understanding of {topic}",
            f"Collect reliable evidence about {topic}",
            f"Identify important applications and developments",
            f"Identify limitations and research gaps",
        ]

    if not search_queries:

        search_queries = [
            topic,
            f"{topic} fundamentals",
            f"{topic} applications",
            f"{topic} benefits",
            f"{topic} limitations",
            f"{topic} recent research",
        ]


    # ---------------------------------------------------------
    # Limit queries
    # ---------------------------------------------------------
    # Prevent unnecessary API calls during autonomous research.

    search_queries = search_queries[:6]
    return {
        "research_plan": research_plan,
        "search_queries": search_queries,
        "research_objectives": research_objectives,

        # Keep existing iteration if available
        "iteration": state.get("iteration", 0),

        # Planner starts the research process
        "needs_more_research": False,
    }
