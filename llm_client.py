import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

AZURE_ENDPOINT = os.getenv("AZURE_ENDPOINT")
AZURE_API_KEY = os.getenv("AZURE_API_KEY")


def call_azure_llm(system_prompt: str, user_prompt: str, temperature=0.2, max_tokens=300):
    if not AZURE_ENDPOINT or not AZURE_API_KEY:
        raise ValueError("Missing AZURE_ENDPOINT or AZURE_API_KEY in .env file")

    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_API_KEY
    }

    payload = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    response = requests.post(AZURE_ENDPOINT, headers=headers, json=payload)

    if response.status_code != 200:
        raise Exception(f"Azure API Error {response.status_code}: {response.text}")

    data = response.json()
    return data["choices"][0]["message"]["content"]

