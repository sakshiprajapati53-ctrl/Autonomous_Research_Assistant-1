import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from langchain_core.messages import AIMessage, HumanMessage
from huggingface_hub import InferenceClient

load_dotenv()

#Gemini

gemini_llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    temperature=0.2,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)

# ollama Models

ollama_llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", "llama3:latest"),
    temperature=0.2,
    num_predict=1000,
)

ollama_llm_1 = ChatOllama(
    model=os.getenv("OLLAMA_MODEL_1", "qwen3:8b"),
    temperature=0.2,
    num_predict=1000,
)

ollama_llm_2 = ChatOllama(
    model=os.getenv("OLLAMA_MODEL_2", "deepseek-r1:8b"),
    temperature=0.2,
    num_predict=1000,
)

# Hugging face

HF_TOKEN = os.getenv("HF_TOKEN")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3-4B")
HF_ENABLED = (os.getenv("HF_ENABLED", "false").lower() == "true")

hf_client = None
if HF_ENABLED and HF_TOKEN:
    hf_client = InferenceClient(
        provider="auto",
        api_key=HF_TOKEN,
        timeout=60,
    )

class HuggingFaceChat:
    """LangChain-compatible Hugging Face adapter."""

    def invoke(self, prompt):
        if hf_client is None:
            raise RuntimeError(
                "Hugging Face is disabled or HF_TOKEN is missing."
            )

        if isinstance(prompt, str):
            messages = [
                {"role": "user", "content": prompt}
            ]
        else:
            messages = [
                {
                    "role": "user",
                    "content": str(prompt)
                }
            ]

        result = hf_client.chat.completions.create(
            model=HF_MODEL,
            messages=messages,
            max_tokens=1000,
            temperature=0.2,
        )

        content = result.choices[0].message.content or ""
        if not content.strip():
            raise ValueError(
                "Hugging Face returned an empty response."
            )
        return AIMessage(content=content)
    
huggingface_llm = HuggingFaceChat()


# Provider registery

PROVIDERS = {
    "gemini": gemini_llm,
    "ollama": ollama_llm,
    "ollama_1": ollama_llm_1,
    "ollama_2": ollama_llm_2,
    "huggingface": huggingface_llm,
}

# 5. Agent wise model routing

LLM_ROUTING = {
    "planner": "gemini",
    "retriever": "ollama",
    "research": "ollama_1",
    "web_research": "huggingface",
    "academic_research": "ollama_1",
    "evidence": "ollama_2",
    "source_evaluator": "huggingface",
    "critic": "gemini",
    "gap": "ollama_2",
    "citation": "ollama",
    "writer": "gemini",
}

# Fallback Configuration

FALLBACKS = {
    "gemini": ["ollama_1","ollama","ollama_2","huggingface"],
    "ollama": ["ollama_1","gemini","ollama_2","huggingface"],
    "ollama_1": ["ollama_2","gemini","ollama","huggingface"],
    "ollama_2": ["ollama_1","gemini","ollama","huggingface"],
    "huggingface": ["ollama_1","ollama_2","gemini","ollama"]
}

# get agent model

def get_llm(agent_name: str):
    """Return the primary LLM assigned to an agent."""
    provider = LLM_ROUTING.get(agent_name)

    if provider is None:
        raise ValueError(
            f"Unknown agent: {agent_name}"
        )
    return PROVIDERS[provider]

#Multi llm Invocation With fallback

def invoke_llm(agent_name: str, prompt: str):
    """Invoke primary LLM and fallback providers."""
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")
    primary = LLM_ROUTING.get(agent_name)

    if primary is None:
        raise ValueError(
            f"Unknown agent: {agent_name}"
        )
    providers_to_try = (
        [primary] + FALLBACKS.get(primary, [])
    )
    last_error = None

    for provider in providers_to_try:
        try:
            print(
                f"\n[LLM] Agent={agent_name} "
                f"Provider={provider}"
            )

            response = PROVIDERS[provider].invoke(prompt.strip())
            content = getattr(response, "content", None)

            if not isinstance(content, str) or not content.strip():
                raise ValueError(
                    "Model returned empty or invalid content."
                )

            print(
                f"[LLM SUCCESS] Agent={agent_name} "
                f"Provider={provider}"
            )

            return response

        except Exception as exc:
            last_error = exc
            print(f"[LLM FAILED] {provider}: {exc}")
            print("[LLM] Trying next provider...")

    raise RuntimeError(
        f"All LLM providers failed for agent "
        f"'{agent_name}'. Last error: {last_error}"
    )

# Simple api response

def generate_response(question: str):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    response = invoke_llm(
        agent_name="research",
        prompt=question.strip(),
    )
    return response.content
