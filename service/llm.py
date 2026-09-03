import google.generativeai as genai
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

import os

print("Tracing:", os.getenv("LANGSMITH_TRACING"))
print("Project:", os.getenv("LANGSMITH_PROJECT"))
print("API Key exists:", bool(os.getenv("LANGSMITH_API_KEY")))

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
)

def generate_response(topic: str):

    prompt = f"""
    You are an autonomous research assistant.Research the following topic:

    {topic}

    Provide:
    1. Key findings
    2. Important concepts
    3. Evidence
    4. Practical applications
    5. Limitations
    6. Final conclusion
    """

    response = llm.invoke(prompt)

    return response.content