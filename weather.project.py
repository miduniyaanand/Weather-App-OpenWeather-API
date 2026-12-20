
import os
import requests
import time
from datetime import datetime
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_KEY")

CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

# Cache to avoid repeated API requests
cache = {}
CACHE_TIME = 600


# Function to get API data
def get_data(url, city):

    key = (url, city.lower())

    if key in cache:
        saved_time, saved_data = cache[key]

        if time.time() - saved_time < CACHE_TIME:
            return saved_data

    try:
        response = requests.get(
            url,
            params={
                "q": city,
                "appid": API_KEY,
                "units": "metric"
            },
            timeout=10
        )

        if response.status_code == 404:
            print("City not found! Please enter a valid city.")
            return None

        if response.status_code == 401:
            print("Invalid API key! Check your OpenWeather API key.")
            return None

        response.raise_for_status()

        data = response.json()

        cache[key] = (time.time(), data)

        return data

    except requests.exceptions.RequestException:
        print("Network error! Check your internet connection.")
        return None


# Function to display current weather
def current_weather(city):

    data = get_data(CURRENT_URL, city)

    if not data:
        return

    print("\n========== CURRENT WEATHER ==========")

    print("City:", data.get("name", city))
    print("Temperature:", data.get("main", {}).get("temp", "N/A"), "°C")
    print("Feels Like:", data.get("main", {}).get("feels_like", "N/A"), "°C")
    print("Humidity:", data.get("main", {}).get("humidity", "N/A"), "%")

    weather = data.get("weather", [{}])[0]

    print("Weather:", weather.get("description", "N/A"))

    wind = data.get("wind", {})

    print("Wind Speed:", wind.get("speed", "N/A"), "m/s")


# Function to display 5-day forecast
def weather_forecast(city):

    data = get_data(FORECAST_URL, city)

    if not data:
        return

    print("\n========== 5 DAY FORECAST ==========")

    daily_data = {}

    for item in data.get("list", []):

        date = item["dt_txt"].split()[0]

        if date not in daily_data:
            daily_data[date] = item

        # Prefer the forecast closest to noon
        if "12:00:00" in item["dt_txt"]:
            daily_data[date] = item

    print(f"{'DATE':<15}{'TEMP':<12}{'WEATHER'}")
    print("-" * 45)

    for date, item in list(daily_data.items())[:5]:

        temperature = item.get("main", {}).get("temp", "N/A")

        description = item.get("weather", [{}])[0].get(
            "description", "N/A"
        )

        print(f"{date:<15}{str(temperature) + ' C':<12}{description}")


# Main program
def main():

    print("====================================")
    print("       WEATHER FORECAST APP")
    print("====================================")

    if not API_KEY:
        print("API key not found!")
        print("Please add OPENWEATHER_KEY to your .env file.")
        return

    while True:

        city = input("\nEnter city name (blank to exit): ").strip()

        if not city:
            print("Thank you for using Weather App!")
            break

        current_weather(city)
        weather_forecast(city)


if __name__ == "__main__":
    main()
