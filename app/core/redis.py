import json
from typing import Any

from redis.asyncio import Redis

from app.core.config import get_settings

_redis: Redis | None = None
_memory_store: dict[str, Any] = {}


def get_redis() -> Redis:
    global _redis
    if _redis is None:
        _redis = Redis.from_url(get_settings().redis_url, decode_responses=True)
    return _redis


class RedisKeys:
    @staticmethod
    def otp(mobile_hash: str) -> str:
        return f"otp:{mobile_hash}"

    @staticmethod
    def otp_limit(mobile_hash: str) -> str:
        return f"otp_limit:{mobile_hash}"

    @staticmethod
    def jwt_blocklist(jti: str) -> str:
        return f"jwt_blocklist:{jti}"

    @staticmethod
    def analytics_cache(key: str) -> str:
        return f"analytics:{key}"


async def cache_get_json(key: str) -> Any | None:
    try:
        value = await get_redis().get(key)
    except Exception:
        value = _memory_store.get(key)
    return json.loads(value) if value else None


async def cache_set_json(key: str, seconds: int, value: Any) -> None:
    encoded = json.dumps(value, default=str)
    try:
        await get_redis().setex(key, seconds, encoded)
    except Exception:
        _memory_store[key] = encoded

