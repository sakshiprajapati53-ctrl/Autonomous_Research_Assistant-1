import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from langchain_core.messages import AIMessage
from huggingface_hub import InferenceClient

load_dotenv()

gemini_llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    temperature=0.2,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)

ollama_llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", "llama3:latest"),
    temperature=0.2,
    num_predict=1000,
)

# optional
HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3-4B")

hf_client = None

# Enable only when explicitly configured.
HF_ENABLED = os.getenv("HF_ENABLED", "false").lower() == "true"

if HF_ENABLED and HF_TOKEN:
    hf_client = InferenceClient(
        provider="auto",
        api_key=HF_TOKEN,
        timeout=60,
    )

class HuggingFaceChat:
    """Adapter that returns a LangChain-compatible AIMessage."""

    def invoke(self, prompt: str):
        if hf_client is None:
            raise RuntimeError(
                "Hugging Face is disabled. Set HF_ENABLED=true "
                "after inference credits are available."
            )

        result = hf_client.chat.completions.create(
            model=HF_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.2,
        )

        content = result.choices[0].message.content or ""

        if not content.strip():
            raise ValueError("Hugging Face returned an empty response.")

        return AIMessage(content=content)


huggingface_llm = HuggingFaceChat()
PROVIDERS = {
    "gemini": gemini_llm,
    "ollama": ollama_llm,
    "huggingface": huggingface_llm,
}

# Hugging Face is deliberately excluded from default routing.
LLM_ROUTING = {
    "planner": "gemini",
    "research": "ollama",
    "web_research": "ollama",
    "academic_research": "ollama",
    "evidence": "ollama",
    "source_evaluator": "gemini",
    "critic": "gemini",
    "gap": "ollama",
    "citation": "ollama",
    "writer": "gemini",
}

# Do not retry the same provider more than once.
FALLBACKS = {
    "gemini": ["ollama"],
    "ollama": ["gemini"],
    "huggingface": ["ollama", "gemini"],
}


def get_llm(agent_name: str):
    """Return the primary model assigned to an agent."""
    provider = LLM_ROUTING.get(agent_name, "ollama")
    return PROVIDERS[provider]


def invoke_llm(agent_name: str, prompt: str):
    """Call the primary provider, then try configured fallbacks."""
    primary = LLM_ROUTING.get(agent_name, "ollama")
    providers_to_try = [primary] + FALLBACKS.get(primary, [])

    last_error = None

    for provider in providers_to_try:
        try:
            print(f"\n[LLM] Agent={agent_name} Provider={provider}")

            response = PROVIDERS[provider].invoke(prompt)
            content = getattr(response, "content", None)

            if not content or not str(content).strip():
                raise ValueError("Model returned an empty response.")

            print(f"[LLM SUCCESS] {provider}")
            return response

        except Exception as exc:
            last_error = exc
            print(f"[LLM FAILED] {provider}: {exc}")
            print("Trying next provider...")

    raise RuntimeError(
        f"All providers failed for agent '{agent_name}'. "
        f"Last error: {last_error}"
    )

def generate_response(question: str):
    """Generate a response for the simple /ask API."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    response = invoke_llm(
        "research",
        question.strip()
    )

    return response.content

