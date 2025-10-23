from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WeatherObservationBase(BaseModel):
    city: str = Field(max_length=128)
    country_code: str | None = Field(default=None, max_length=8)
    temperature_c: float
    conditions: str
    humidity: float | None = None
    wind_speed_kph: float | None = None
    fetched_at: datetime
    raw_payload: dict[str, Any]


class WeatherObservationResponse(WeatherObservationBase):
    cache_hit: bool = False
