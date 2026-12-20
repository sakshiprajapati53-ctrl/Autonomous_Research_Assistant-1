import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
load_dotenv()

token = os.getenv("HF_TOKEN")
if not token:
    raise ValueError("HF_TOKEN missing in .env file")

client = InferenceClient(
    provider="auto",
    api_key=token,
    timeout=60,
)

model = os.getenv("HF_MODEL", "deepseek-ai/DeepSeek-V3-0324")
response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "user",
            "content": "Explain AI agents in two simple sentences."
        }
    ],
    max_tokens=100,
)

print(response.choices[0].message.content)
