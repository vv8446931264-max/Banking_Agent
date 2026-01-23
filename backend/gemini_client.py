import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")
API_KEY = os.getenv("GEMINI_API_KEY")

MAX_RETRIES = 5
RETRYABLE_CODES = {429, 500, 502, 503}


def call_gemini(prompt: str, model: str = "gemini-2.5-flash") -> dict:
    """Send a prompt to Gemini and return the response in a normalised format."""
    url = f"{BASE_URL}/models/{model}:generateContent?key={API_KEY}"

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"You are a helpful banking assistant. Use ONLY the provided context.\n\n{prompt}"}
                ]
            }
        ],
        "generationConfig": {"temperature": 0.0},
    }

    wait = 1
    for attempt in range(MAX_RETRIES):
        resp = requests.post(url, json=payload, timeout=30)

        if resp.status_code == 200:
            body = resp.json()
            text = body["candidates"][0]["content"]["parts"][0]["text"]
            # normalise into a common format the rest of the app expects
            return {"choices": [{"message": {"content": text}}]}

        if resp.status_code in RETRYABLE_CODES:
            time.sleep(wait)
            wait *= 2
            continue

        raise RuntimeError(f"Gemini returned {resp.status_code}: {resp.text}")

    raise RuntimeError("Gemini API failed after multiple retries")
