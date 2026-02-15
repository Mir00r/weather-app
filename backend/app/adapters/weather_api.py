"""Weather API adapter — handles external OpenWeatherMap API calls.

Implements:
- Async circuit breaker
- Retry with exponential backoff (tenacity)
- Timeout handling
"""

from __future__ import annotations

import logging
import time
from typing import Any

import httpx
from tenacity import (
    RetryError,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import get_settings
from app.core.exceptions import (
    CircuitBreakerOpenError,
    WeatherAPIError,
    WeatherAPITimeoutError,
)

logger = logging.getLogger(__name__)


class AsyncCircuitBreaker:
    """Simple async-compatible circuit breaker."""

    def __init__(self, fail_max: int = 5, reset_timeout: int = 30) -> None:
        self._fail_max = fail_max
        self._reset_timeout = reset_timeout
        self._fail_count = 0
        self._last_failure_time: float = 0
        self._state = "closed"  # closed | open | half-open

    @property
    def is_open(self) -> bool:
        if self._state == "open":
            if time.monotonic() - self._last_failure_time >= self._reset_timeout:
                self._state = "half-open"
                return False
            return True
        return False

    def record_success(self) -> None:
        self._fail_count = 0
        self._state = "closed"

    def record_failure(self) -> None:
        self._fail_count += 1
        self._last_failure_time = time.monotonic()
        if self._fail_count >= self._fail_max:
            self._state = "open"
            logger.warning("Circuit breaker OPENED after %d failures", self._fail_count)


# Shared circuit breaker instance
_settings = get_settings()
weather_circuit_breaker = AsyncCircuitBreaker(
    fail_max=_settings.cb_fail_max,
    reset_timeout=_settings.cb_reset_timeout,
)


class WeatherAPIAdapter:
    """Adapter for the OpenWeatherMap API.

    Responsibilities:
    - Make HTTP calls to the external weather API
    - Apply circuit breaker protection
    - Retry transient failures
    - Parse raw response into a normalized dict
    """

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._settings = get_settings()
        self._http_client = http_client

    async def _get_client(self) -> httpx.AsyncClient:
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(timeout=10.0)
        return self._http_client

    @retry(
        retry=retry_if_exception_type((httpx.TransportError, httpx.TimeoutException)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _call_api(self, lat: float, lon: float) -> dict[str, Any]:
        """Make the actual HTTP GET to OpenWeatherMap with retry."""
        client = await self._get_client()
        url = f"{self._settings.weather_api_base_url}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self._settings.weather_api_key,
            "units": "metric",
        }
        logger.info("Calling weather API: lat=%s lon=%s", lat, lon)
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()

    async def fetch_weather(self, lat: float, lon: float) -> dict[str, Any]:
        """Fetch weather data with circuit breaker protection.

        Returns a normalized dict suitable for WeatherResponse.
        """
        if weather_circuit_breaker.is_open:
            logger.error("Circuit breaker OPEN for weather API")
            raise CircuitBreakerOpenError()

        try:
            raw = await self._call_api(lat, lon)
            weather_circuit_breaker.record_success()
            return self._parse_response(raw)
        except httpx.TimeoutException:
            weather_circuit_breaker.record_failure()
            logger.error("Weather API timeout: lat=%s lon=%s", lat, lon)
            raise WeatherAPITimeoutError()
        except RetryError as e:
            weather_circuit_breaker.record_failure()
            logger.error("Weather API retries exhausted: %s", str(e))
            raise WeatherAPIError("Weather service unavailable after retries")
        except httpx.HTTPStatusError as e:
            weather_circuit_breaker.record_failure()
            logger.error("Weather API HTTP error %d: %s", e.response.status_code, str(e))
            raise WeatherAPIError(f"Weather API returned status {e.response.status_code}")
        except (WeatherAPITimeoutError, WeatherAPIError):
            raise
        except Exception as e:
            weather_circuit_breaker.record_failure()
            logger.exception("Unexpected weather API error: %s", str(e))
            raise WeatherAPIError()

    @staticmethod
    def _parse_response(raw: dict[str, Any]) -> dict[str, Any]:
        """Normalize raw OpenWeatherMap response to our schema."""
        main = raw.get("main", {})
        wind = raw.get("wind", {})
        weather_info = raw.get("weather", [{}])[0]

        return {
            "location": raw.get("name", "Unknown"),
            "temperature": main.get("temp", 0.0),
            "humidity": main.get("humidity", 0),
            "wind_speed": wind.get("speed", 0.0),
            "condition": weather_info.get("description", "Unknown").title(),
            "icon": weather_info.get("icon", ""),
            "feels_like": main.get("feels_like", 0.0),
            "pressure": main.get("pressure", 0),
        }

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._http_client:
            await self._http_client.aclose()
