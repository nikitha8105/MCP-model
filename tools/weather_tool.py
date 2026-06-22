import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")

def get_weather(city):

    print("City:", city)
    print("API Key:", API_KEY[:5] + "..." if API_KEY else None)

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units=metric"
    )

    print("URL:", url)

    response = requests.get(url)

    print("Status:", response.status_code)
    print("Response:", response.text)

    data = response.json()

    if response.status_code != 200:
        return "City not found"

    return {
        "city": city,
        "temperature": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "condition": data["weather"][0]["description"]
    }