import os
from dotenv import load_dotenv
from service.llm import invoke_llm, HF_ENABLED
load_dotenv()

def check_provider(agent_name, provider_name):
    print(f"\nTesting {provider_name}")

    try:
        response = invoke_llm(
            agent_name,
            "Reply with exactly: CONNECTION_OK"
        )

        print(f"SUCCESS: {provider_name}")
        print("Response:", response.content[:200])

    except Exception as exc:
        print(f"FAILED: {provider_name}")
        print("Error:", str(exc)[:500])

if __name__ == "__main__":
    print("---LLM HEALTH CHECK ----")
    print("Hugging Face enabled:", HF_ENABLED)

    # Research routes to Ollama first, then Gemini.
    check_provider("research", "Ollama -> Gemini fallback")

    # Planner routes to Gemini first, then Ollama.
    check_provider("planner", "Gemini -> Ollama fallback")
