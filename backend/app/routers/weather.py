import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from redis.asyncio import Redis
from sqlalchemy.orm import Session

from ..models import WeatherObservation
from ..redis_cache import get_redis
from ..schemas import WeatherObservationResponse
from ..weather_client import WeatherClientError, fetch_weather
from ..database import get_db
from ..config import get_settings

router = APIRouter(prefix="/weather", tags=["weather"])
settings = get_settings()


def _build_cache_key(city: str, country_code: str | None) -> str:
    normalized_city = city.strip().lower()
    normalized_country = (country_code or "").strip().lower()
    return f"weather:{normalized_city}:{normalized_country}"


@router.get("/", response_model=WeatherObservationResponse)
async def get_weather(
    city: str = Query(..., min_length=1, max_length=128),
    country_code: str | None = Query(default=None, min_length=2, max_length=8),
    redis: Redis = Depends(get_redis),
    db: Session = Depends(get_db),
) -> WeatherObservationResponse:
    normalized_city = city.strip().lower()
    normalized_country = country_code.strip().lower() if country_code else None
    cache_key = _build_cache_key(normalized_city, normalized_country)

    cached_value = await redis.get(cache_key)
    if cached_value:
        payload = json.loads(cached_value)
        return WeatherObservationResponse(**payload, cache_hit=True)

    try:
        weather_payload = await fetch_weather(city, country_code)
    except WeatherClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    current = weather_payload["currentConditions"]
    query = db.query(WeatherObservation).filter(WeatherObservation.city == normalized_city)
    if normalized_country is None:
        observation = query.filter(WeatherObservation.country_code.is_(None)).one_or_none()
    else:
        observation = query.filter(WeatherObservation.country_code == normalized_country).one_or_none()

    fetched_at = datetime.now(timezone.utc)
    serialized_payload = json.dumps(weather_payload["raw"])

    if observation:
        observation.temperature_c = float(current.get("temp", 0.0))
        observation.conditions = str(current.get("conditions", ""))
        observation.humidity = float(current["humidity"]) if "humidity" in current else None
        observation.wind_speed_kph = float(current["windspeed"]) if "windspeed" in current else None
        observation.fetched_at = fetched_at
        observation.raw_payload = serialized_payload
    else:
        observation = WeatherObservation(
            city=normalized_city,
            country_code=normalized_country,
            temperature_c=float(current.get("temp", 0.0)),
            conditions=str(current.get("conditions", "")),
            humidity=float(current["humidity"]) if "humidity" in current else None,
            wind_speed_kph=float(current["windspeed"]) if "windspeed" in current else None,
            fetched_at=fetched_at,
            raw_payload=serialized_payload,
        )
        db.add(observation)

    db.commit()
    db.refresh(observation)

    response_payload = WeatherObservationResponse(
        city=observation.city,
        country_code=observation.country_code,
        temperature_c=observation.temperature_c,
        conditions=observation.conditions,
        humidity=observation.humidity,
        wind_speed_kph=observation.wind_speed_kph,
        fetched_at=observation.fetched_at,
        raw_payload=json.loads(observation.raw_payload),
        cache_hit=False,
    )

    await redis.set(cache_key, response_payload.model_dump_json(), ex=settings.cache_ttl_seconds)

    return response_payload
