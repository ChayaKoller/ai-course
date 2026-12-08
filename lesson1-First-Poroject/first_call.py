import truststore
truststore.inject_into_ssl()
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.anthropic.com/v1/messages"

headers = {
    "x-api-key": os.environ["ANTHROPIC_API_KEY"],  # who we are
    "anthropic-version": "2026-10-21",            # which API version we speak
    "content-type": "application/json",           # the body is JSON
}

body = {
    "model": "claude-opus-5-5",
    "max_tokens": 16000,
    "messages": [
        {"role": "user", "content": "כמה הם 20% מתוך 150?"}
    ],
}

response = requests.post(API_URL, headers=headers, json=body)
data = response.json()

# 1. The raw answer, exactly as the server sent it
print(json.dumps(data, indent=2, ensure_ascii=False))

# 2. Only the text parts
for block in data.get("content", []):
    if block["type"] == "text":
        print("\nAnswer:", block["text"])