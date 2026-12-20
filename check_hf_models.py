
import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("HF_TOKEN")

if not token:
    raise ValueError("HF_TOKEN missing in .env file")

url = "https://huggingface.co/api/models"

params = {
    "inference_provider": "all",
    "pipeline_tag": "text-generation",
    "limit": 30,
    "sort": "downloads",
    "direction": "-1",
}

response = requests.get(
    url,
    params=params,
    headers={"Authorization": f"Bearer {token}"},
    timeout=30,
)

print("Status:", response.status_code)

if response.status_code != 200:
    print(response.text)
    raise SystemExit("Could not fetch model list")

for model in response.json():
    print(model.get("id"))
