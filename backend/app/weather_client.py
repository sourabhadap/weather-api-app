from collections.abc import Mapping
from datetime import datetime
from typing import Any

import httpx

from .config import get_settings

settings = get_settings()


class WeatherClientError(Exception):
    """Raised when the upstream weather API cannot be reached or responds with error."""


async def fetch_weather(city: str, country_code: str | None = None) -> dict[str, Any]:
    """Call the upstream weather API for the provided location."""
    location = f"{city},{country_code}" if country_code else city
    params = {
        "unitGroup": "metric",
        "include": "current",
        "key": settings.weather_api_key,
        "contentType": "json",
    }
    url = f"{settings.weather_api_base_url}/{location}"

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(url, params=params)

    if response.status_code != 200:
        raise WeatherClientError(f"Weather API responded with {response.status_code}: {response.text}")

    payload: dict[str, Any] = response.json()
    current_conditions = payload.get("currentConditions")
    if not isinstance(current_conditions, Mapping):
        raise WeatherClientError("Current conditions missing from response")

    current_conditions["resolvedAddress"] = payload.get("resolvedAddress")
    current_conditions["timezone"] = payload.get("timezone")
    current_conditions["fetchedAt"] = datetime.utcnow().isoformat()

    return {"currentConditions": current_conditions, "raw": payload}
