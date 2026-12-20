from service.llm import invoke_llm
if __name__ == "__main__":
    for agent in ["research", "planner"]:
        print(f"\nTesting agent: {agent}")

        try:
            response = invoke_llm(agent,"Explain autonomous AI research agents in two sentences.")
            print(response.content)

        except Exception as exc:
            print(f"TEST FAILED: {exc}")
