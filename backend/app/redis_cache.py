from fastapi import Request
from redis.asyncio import Redis


async def get_redis(request: Request) -> Redis:
    """Fetch the shared Redis client from the FastAPI application state."""
    redis_client: Redis | None = getattr(request.app.state, "redis", None)
    if redis_client is None:
        raise RuntimeError("Redis client not initialized")
    return redis_client
