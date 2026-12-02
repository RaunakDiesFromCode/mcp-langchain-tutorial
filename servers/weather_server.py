"""Async MCP server exposing live weather tools over streamable-http.

Why `streamable-http` instead of `stdio`?
- `stdio` is great for local tools spawned per client.
- `streamable-http` runs as a persistent web service (default: http://127.0.0.1:8000/mcp)
  so multiple clients or remote agents can connect over HTTP without spawning a
  new process every time.

Run this server in its own terminal before running a client that connects to it:
    python servers/weather_server.py
"""

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Weather")


@mcp.tool()
async def get_weather(location: str) -> str:
    """Get current weather for a city or location using Open-Meteo (no API key needed)."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        geo_resp = await client.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location, "count": 1},
        )
        geo_resp.raise_for_status()
        geo = geo_resp.json()

        if not geo.get("results"):
            return f"Location '{location}' not found."

        place = geo["results"][0]

        weather_resp = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,"
                    "apparent_temperature,wind_speed_10m"
                ),
            },
        )
        weather_resp.raise_for_status()
        weather = weather_resp.json()["current"]

        return (
            f"Weather in {place['name']} ({place.get('country', '')}): "
            f"{weather['temperature_2m']}°C, "
            f"feels like {weather['apparent_temperature']}°C, "
            f"humidity {weather['relative_humidity_2m']}%, "
            f"wind {weather['wind_speed_10m']} km/h."
        )


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
