from fastapi import FastAPI
from pydantic import BaseModel

from fastapi.middleware.cors import CORSMiddleware

from dotenv import load_dotenv

import requests
import os
import ssl
import urllib3
import time

try:
    from tools.weather_tool import get_weather
except ImportError:
    from backend.tools.weather_tool import get_weather

try:
    from tools.calculator_tool import calculate
except ImportError:
    from backend.tools.calculator_tool import calculate

# Disable SSL warnings and verification for development
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
ssl._create_default_https_context = ssl._create_unverified_context

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Models to try in order (primary first, then fallbacks)
GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
    "gemini-2.5-flash-lite",
]

# Status codes that should trigger trying the next model
RETRY_STATUS_CODES = {404, 429, 500, 503}


def call_gemini(api_key: str, question: str):
    """
    Try each model in GEMINI_MODELS in order.
    Falls back to the next model on any RETRY_STATUS_CODES error.
    Returns (answer_text, None) on success or (None, error_message) on total failure.
    """
    payload = {
        "contents": [{
            "parts": [{
                "text": question
            }]
        }],
        "tools": [{"googleSearch": {}}]
    }

    last_error = None

    for i, model in enumerate(GEMINI_MODELS):
        url = (
            f"https://generativelanguage.googleapis.com/v1beta"
            f"/models/{model}:generateContent?key={api_key}"
        )

        try:
            # Brief backoff between retries (not on the first attempt)
            if i > 0:
                time.sleep(1.5)

            response = requests.post(url, json=payload, verify=False, timeout=30)

            if response.status_code in RETRY_STATUS_CODES:
                if response.status_code == 429:
                    last_error = (
                        f"Model `{model}` is rate-limited (429). "
                        f"Trying next model..."
                    )
                else:
                    last_error = (
                        f"Model `{model}` returned {response.status_code}. "
                        f"Trying next model..."
                    )
                print(f"[WARN] {last_error}")
                continue  # Try the next model

            # For other non-2xx codes, raise immediately
            response.raise_for_status()

            resp_json = response.json()

            # Extract text from response parts (handles grounded + non-grounded)
            parts = resp_json["candidates"][0]["content"]["parts"]
            answer_parts = [p["text"] for p in parts if "text" in p]
            answer = "\n".join(answer_parts)

            return answer, None

        except requests.exceptions.Timeout:
            last_error = f"Model `{model}` timed out. Trying next model..."
            print(f"[WARN] {last_error}")
            continue

        except requests.exceptions.RequestException as e:
            last_error = str(e)
            # Only continue to next model if it looks like a server-side error
            status = getattr(e.response, "status_code", None) if hasattr(e, "response") else None
            if status in RETRY_STATUS_CODES:
                continue
            break

    # All models failed
    if "429" in str(last_error) or "rate-limited" in str(last_error).lower():
        return None, (
            "⚠️ **Rate limit reached.** All Gemini models are currently busy. "
            "Please wait a moment and try again."
        )

    return None, f"❌ All models failed. Last error: {last_error}"


@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "MCP weather backend is running!",
        "endpoints": {
            "root": "/",
            "weather": "/weather?city={city}",
            "calculate": "/calculate?expression={expression}",
            "chat": "/chat (POST)",
            "docs": "/docs"
        }
    }


@app.get("/weather")
def weather(city: str):
    return get_weather(city)


@app.get("/calculate")
def do_calculate(expression: str):
    return {"result": calculate(expression)}


class ChatRequest(BaseModel):
    message: str


@app.post("/chat")
def chat(data: ChatRequest):
    question = data.message

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return {
                "answer": "❌ **Error:** `GEMINI_API_KEY` not found in `.env` file. Please add your API key."
            }

        answer, error = call_gemini(api_key, question)

        if error:
            return {"answer": error}

        return {"answer": answer}

    except Exception as e:
        return {
            "answer": f"❌ **Unexpected error:** {str(e)}"
        }