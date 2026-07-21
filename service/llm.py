from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0.7
)

def generate_response(prompt: str):
    response = llm.invoke(prompt)

    return response.content