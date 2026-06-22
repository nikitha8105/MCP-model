from google import genai
from dotenv import load_dotenv
import requests
import os

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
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

        answer = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        print("\n", answer.text)

    else:

        answer = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=query
        )

        print("\n", answer.text)