import requests
import os
import certifi
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")


def get_weather(city):

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}"
        f"&appid={API_KEY}"
        f"&units=metric"
    )

    try:
        response = requests.get(url, verify=False)
        data = response.json()
        if response.status_code == 200:
            return {
                "city": city,
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "condition": data["weather"][0]["description"]
            }
    except Exception:
        pass

    # Mock weather fallback if API call fails or key is missing
    return {
        "city": city,
        "temperature": 20.0,
        "humidity": 60,
        "condition": "mocked partly cloudy (Weather API key is invalid/missing)"
    }