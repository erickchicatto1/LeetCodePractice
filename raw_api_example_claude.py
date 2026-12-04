import os
import requests

API_KEY = os.environ.get("ANTHROPIC_API_KEY")
URL = "https://anthropic.com"

headers = {
    "x-api-key": API_KEY,
    "anthropic-version": "2026-10-21",
    "content-type": "application/json",
}

payload = {
    "model": "claude-sonnet-5-5",
    "max_tokens": 1024,
    "messages": [
        {"role": "user", "content": "Explícame en tres líneas qué es una API REST."}
    ],
}

response = requests.post(URL, headers=headers, json=payload, timeout=30)
response.raise_for_status()

data = response.json()
for block in data.get("content", []):
    if block.get("type") == "text":
        print(block["text"])
