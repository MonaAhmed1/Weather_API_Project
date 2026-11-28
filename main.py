"""Weather API Project.

Fetches current weather data from the OpenWeatherMap API, stores the
relevant values in a WeatherInfo object, and prints a formatted summary.
"""

import os
import sys
from dataclasses import dataclass

import requests
from dotenv import load_dotenv

API_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT = 10  # seconds
PLACEHOLDER_KEY = "YOUR_OPENWEATHERMAP_API_KEY"


class WeatherError(Exception):
    """Raised for any problem we want to show to the user as a clear message."""


@dataclass
class WeatherInfo:
    """Stores only the weather values we need (not the whole JSON)."""

    city_name: str
    country: str
    temperature: float
    feels_like: float
    description: str
    humidity: int
    wind_speed: float

    def display_summary(self):
        """Print the weather information in a clean layout."""
        line = "=" * 40
        print(line)
        print("WEATHER INFORMATION".center(40))
        print(line)
        print()
        print(f"City          : {self.city_name}")
        print(f"Country       : {self.country}")
        print(f"Temperature   : {self.temperature:.1f}°C")
        print(f"Feels Like    : {self.feels_like:.1f}°C")
        print(f"Description   : {self.description.title()}")
        print(f"Humidity      : {self.humidity}%")
        print(f"Wind Speed    : {self.wind_speed} m/s")
        print()
        print(line)
        print("Weather data retrieved successfully!")
        print(line)


def load_api_key():
    """Load the API key from the .env file (or environment)."""
    # "utf-8-sig" also accepts files that start with a hidden BOM marker
    # (Windows Notepad can add one).
    try:
        load_dotenv(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise WeatherError(
            "The .env file is not saved as UTF-8. Re-save it as UTF-8 "
            "(see the README troubleshooting section)."
        ) from None
    api_key = os.getenv("API_KEY", "").strip().strip("\"'")
    if not api_key or api_key == PLACEHOLDER_KEY:
        raise WeatherError(
            "API key is missing. Open the .env file, make sure it contains one "
            "line like API_KEY=your_key (no quotes, no spaces), replace the "
            "placeholder with your OpenWeatherMap API key, and save it as UTF-8."
        )
    return api_key


def fetch_weather(city_name, api_key):
    """Send the HTTP GET request and return the parsed JSON (a dict)."""
    params = {"q": city_name, "appid": api_key, "units": "metric"}

    try:
        response = requests.get(API_URL, params=params, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.Timeout:
        raise WeatherError("The request timed out. Please try again later.") from None
    except requests.exceptions.ConnectionError:
        raise WeatherError(
            "Could not connect to the server. Check your internet connection."
        ) from None
    except requests.exceptions.RequestException:
        # Do not include the original error: its text can contain the URL (and key).
        raise WeatherError("An unexpected network error occurred.") from None

    if response.status_code == 401:
        raise WeatherError("Invalid API key. Please check the key in your .env file.")
    if response.status_code == 404:
        raise WeatherError(f"City '{city_name}' was not found. Check the spelling.")
    if response.status_code == 429:
        raise WeatherError("Too many requests. Please wait a moment and try again.")
    if response.status_code != 200:
        raise WeatherError(f"The server returned an HTTP error (status {response.status_code}).")

    try:
        return response.json()
    except ValueError:
        raise WeatherError("The server sent a response that is not valid JSON.") from None


def parse_weather_data(json_data):
    """Extract the needed values from the JSON and build a WeatherInfo."""
    try:
        return WeatherInfo(
            city_name=json_data["name"],
            country=json_data["sys"]["country"],
            temperature=json_data["main"]["temp"],
            feels_like=json_data["main"]["feels_like"],
            description=json_data["weather"][0]["description"],
            humidity=json_data["main"]["humidity"],
            wind_speed=json_data["wind"]["speed"],
        )
    except (KeyError, IndexError, TypeError):
        raise WeatherError("The weather data is incomplete or has an unexpected format.") from None


def main():
    """Run the whole application. hello"""
    try:
        api_key = load_api_key()
        city_name = input("Enter a city name: ").strip()
        if not city_name:
            raise WeatherError("City name cannot be empty.")

        json_data = fetch_weather(city_name, api_key)
        weather = parse_weather_data(json_data)
        print()
        weather.display_summary()
    except WeatherError as error:
        print(f"Error: {error}")
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        sys.exit(1)


if __name__ == "__main__":
    main()
