from google import genai
from dotenv import load_dotenv
import requests
import os

import httpx

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"httpx_client": httpx.Client(verify=False)}
)


def generate_content_with_fallback(client, contents):
    try:
        return client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents
        )
    except Exception:
        try:
            return client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=contents
            )
        except Exception:
            return client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=contents
            )


while True:

    query = input("\nAsk: ")

    if query.lower() == "exit":
        break

    if "weather" in query.lower():

        city = input(
            "Enter city: "
        )

        response = requests.get(
            "http://127.0.0.1:8000/weather",
            params={"city": city}
        )

        weather = response.json()

        prompt = f"""
Current Weather:

{weather}

Explain weather in simple words.
"""

        answer = generate_content_with_fallback(client, prompt)

        print("\n", answer.text)

    else:

        answer = generate_content_with_fallback(client, query)

        print("\n", answer.text)