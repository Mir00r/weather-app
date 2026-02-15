"""Redis cache client for weather data caching."""

from __future__ import annotations

import json
import logging
from typing import Any

import redis.asyncio as aioredis

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class CacheClient:
    """Async Redis cache wrapper with TTL support."""

    def __init__(self, redis_client: aioredis.Redis | None = None) -> None:
        self._client = redis_client
        self._settings = get_settings()

    async def connect(self) -> None:
        """Establish Redis connection."""
        if self._client is None:
            try:
                self._client = aioredis.from_url(
                    self._settings.redis_url,
                    decode_responses=True,
                    socket_connect_timeout=5,
                )
                await self._client.ping()
                logger.info("Redis connection established")
            except Exception:
                logger.warning("Redis unavailable — caching disabled")
                self._client = None

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._client:
            await self._client.close()
            logger.info("Redis connection closed")

    async def get(self, key: str) -> dict[str, Any] | None:
        """Retrieve cached value by key."""
        if not self._client:
            return None
        try:
            raw = await self._client.get(key)
            if raw:
                logger.debug("Cache HIT: %s", key)
                return json.loads(raw)
            logger.debug("Cache MISS: %s", key)
            return None
        except Exception:
            logger.warning("Cache get error for key %s", key)
            return None

    async def set(self, key: str, value: dict[str, Any], ttl: int | None = None) -> None:
        """Store value with optional TTL (defaults to config)."""
        if not self._client:
            return
        try:
            ttl = ttl or self._settings.cache_ttl_seconds
            await self._client.set(key, json.dumps(value), ex=ttl)
            logger.debug("Cache SET: %s (TTL=%ds)", key, ttl)
        except Exception:
            logger.warning("Cache set error for key %s", key)

    @staticmethod
    def make_weather_key(lat: float, lon: float) -> str:
        """Generate a cache key for weather coordinates (rounded to 2 decimals)."""
        return f"weather:{round(lat, 2)}:{round(lon, 2)}"


# Global singleton
cache_client = CacheClient()
