import json
from urllib.request import urlopen


def get_current_weather(latitude: float, longitude: float) -> dict:
    """Fetch current weather data for a location."""

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current=temperature_2m,relative_humidity_2m,"
        "precipitation,wind_speed_10m"
    )

    with urlopen(url, timeout=10) as response:
        data = json.load(response)

    current = data["current"]

    return {
        "source": "open-meteo",
        "location": {
            "latitude": latitude,
            "longitude": longitude,
        },
        "observed_at": current["time"],
        "weather": {
            "temperature_c": current["temperature_2m"],
            "humidity_percent": current["relative_humidity_2m"],
            "precipitation_mm": current["precipitation"],
            "wind_speed_kmh": current["wind_speed_10m"],
        },
    }