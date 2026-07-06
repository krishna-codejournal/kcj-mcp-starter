"""
kcj-mcp-starter: weather.py

A simple MCP server tool that returns REAL weather data for a given location,
using the free Open-Meteo API (no API key required).

Flow:
  1. location (string) -> geocode to lat/lon via Open-Meteo Geocoding API
  2. lat/lon -> fetch current weather + short forecast via Open-Meteo Forecast API
  3. Format a readable response back to Claude

Requires: pip install httpx mcp
"""

import sys
from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("WeatherTool")


GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# WMO weather interpretation codes -> human readable text
WMO_CODES = {
    0: "clear sky",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "fog",
    48: "depositing rime fog",
    51: "light drizzle",
    53: "moderate drizzle",
    55: "dense drizzle",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    71: "slight snow",
    73: "moderate snow",
    75: "heavy snow",
    80: "slight rain showers",
    81: "moderate rain showers",
    82: "violent rain showers",
    95: "thunderstorm",
    96: "thunderstorm with slight hail",
    99: "thunderstorm with heavy hail",
}


async def geocode_location(location: str) -> dict[str, Any] | None:
    """Look up latitude/longitude/name for a free-text location string."""
    params = {"name": location, "count": 1, "language": "en", "format": "json"}
    async with httpx.AsyncClient() as client:
        resp = await client.get(GEOCODE_URL, params=params, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
        print(f"Geocode response for '{location}': {data}")

    results = data.get("results")
    if not results:
        return None

    top = results[0]
    return {
        "name": top.get("name"),
        "admin1": top.get("admin1"),  # state/province
        "country": top.get("country"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
    }


async def fetch_weather(lat: float, lon: float) -> dict[str, Any]:
    """Fetch current conditions + 3-day forecast for given coordinates."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_probability_max",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto",
        "forecast_days": 3,
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(FORECAST_URL, params=params, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
        print(f"Forecast response for coordinates ({lat}, {lon}): {data}")
        return data


def describe_code(code: int) -> str:
    return WMO_CODES.get(code, f"unknown conditions (code {code})")


@mcp.tool()
async def get_weather(location: str) -> str:
    """
    Gets the current weather and short forecast for a given location.

    Args:
        location: A city, state, or country name (e.g. "Raleigh", "California", "Japan")
    """
    print(f"weather.py: get_weather called with location={location}", file=sys.stderr)
    place = await geocode_location(location)
    if place is None:
        return f"Sorry, I couldn't find a location matching '{location}'."

    data = await fetch_weather(place["latitude"], place["longitude"])

    current = data.get("current", {})
    daily = data.get("daily", {})

    place_label = ", ".join(
        part for part in [place["name"], place.get("admin1"), place.get("country")] if part
    )

    lines = [
        f"Weather for {place_label}:",
        f"- Currently: {current.get('temperature_2m')}°F, "
        f"{describe_code(current.get('weather_code', -1))}, "
        f"wind {current.get('wind_speed_10m')} mph",
        "",
        "3-day forecast:",
    ]

    dates = daily.get("time", [])
    highs = daily.get("temperature_2m_max", [])
    lows = daily.get("temperature_2m_min", [])
    codes = daily.get("weather_code", [])
    rain_chance = daily.get("precipitation_probability_max", [])

    for i in range(len(dates)):
        lines.append(
            f"  {dates[i]}: high {highs[i]}°F / low {lows[i]}°F, "
            f"{describe_code(codes[i])}, {rain_chance[i]}% chance of rain"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    print("weather.py: server process started", file=sys.stderr)
    mcp.run(transport="stdio")