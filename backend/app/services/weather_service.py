"""Weather service — orchestrates adapter + cache for weather data retrieval."""

from __future__ import annotations

import logging
from typing import Any

from app.adapters.weather_api import WeatherAPIAdapter
from app.core.cache import CacheClient
from app.models.schemas import WeatherResponse

logger = logging.getLogger(__name__)


class WeatherService:
    """Business logic layer for weather operations.

    Responsibilities:
    - Check cache before calling external API
    - Delegate to adapter for API calls
    - Populate cache after successful fetch
    - Return validated WeatherResponse
    """

    def __init__(
        self,
        adapter: WeatherAPIAdapter,
        cache: CacheClient,
    ) -> None:
        self._adapter = adapter
        self._cache = cache

    async def get_current_weather(self, lat: float, lon: float) -> WeatherResponse:
        """Get current weather for given coordinates.

        Flow:
        1. Check Redis cache
        2. If miss → call adapter
        3. Store result in cache
        4. Return WeatherResponse
        """
        cache_key = CacheClient.make_weather_key(lat, lon)

        # 1. Try cache
        cached = await self._cache.get(cache_key)
        if cached:
            logger.info("Serving from cache: lat=%s lon=%s", lat, lon)
            return WeatherResponse(**cached)

        # 2. Fetch from external API
        logger.info("Fetching from API: lat=%s lon=%s", lat, lon)
        data: dict[str, Any] = await self._adapter.fetch_weather(lat, lon)

        # 3. Build response
        weather = WeatherResponse(**data)

        # 4. Cache the result
        await self._cache.set(cache_key, weather.model_dump())
        logger.info("Cached weather for: %s", weather.location)

        return weather
