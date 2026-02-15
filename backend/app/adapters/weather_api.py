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
        sys_info = raw.get("sys", {})

        return {
            "location": raw.get("name", "Unknown"),
            "temperature": main.get("temp", 0.0),
            "humidity": main.get("humidity", 0),
            "wind_speed": wind.get("speed", 0.0),
            "condition": weather_info.get("description", "Unknown").title(),
            "icon": weather_info.get("icon", ""),
            "feels_like": main.get("feels_like", 0.0),
            "pressure": main.get("pressure", 0),
            "sunrise": sys_info.get("sunrise", 0),
            "sunset": sys_info.get("sunset", 0),
            "visibility": raw.get("visibility", 0),
        }

    # ---- Forecast ----

    @retry(
        retry=retry_if_exception_type((httpx.TransportError, httpx.TimeoutException)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _call_forecast_api(self, lat: float, lon: float) -> dict[str, Any]:
        """Call OpenWeatherMap 5-day / 3-hour forecast."""
        client = await self._get_client()
        url = f"{self._settings.weather_api_base_url}/forecast"
        params = {
            "lat": lat, "lon": lon,
            "appid": self._settings.weather_api_key,
            "units": "metric",
        }
        logger.info("Calling forecast API: lat=%s lon=%s", lat, lon)
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()

    async def fetch_forecast(self, lat: float, lon: float) -> dict[str, Any]:
        """Fetch 5-day forecast with circuit breaker."""
        if weather_circuit_breaker.is_open:
            raise CircuitBreakerOpenError()

        try:
            raw = await self._call_forecast_api(lat, lon)
            weather_circuit_breaker.record_success()
            return self._parse_forecast(raw)
        except httpx.TimeoutException:
            weather_circuit_breaker.record_failure()
            raise WeatherAPITimeoutError()
        except RetryError:
            weather_circuit_breaker.record_failure()
            raise WeatherAPIError("Weather service unavailable after retries")
        except httpx.HTTPStatusError as e:
            weather_circuit_breaker.record_failure()
            raise WeatherAPIError(f"Weather API returned status {e.response.status_code}")
        except (WeatherAPITimeoutError, WeatherAPIError, CircuitBreakerOpenError):
            raise
        except Exception as e:
            weather_circuit_breaker.record_failure()
            logger.exception("Unexpected forecast API error: %s", str(e))
            raise WeatherAPIError()

    @staticmethod
    def _parse_forecast(raw: dict[str, Any]) -> dict[str, Any]:
        """Aggregate 3-hourly slots into daily summaries."""
        from collections import defaultdict
        city = raw.get("city", {}).get("name", "Unknown")
        items = raw.get("list", [])

        daily: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "temps": [], "humidities": [], "winds": [],
            "condition": "", "icon": "",
        })
        for item in items:
            dt_txt: str = item.get("dt_txt", "")
            date = dt_txt.split(" ")[0] if dt_txt else ""
            if not date:
                continue
            main = item.get("main", {})
            wind = item.get("wind", {})
            weather = item.get("weather", [{}])[0]

            daily[date]["temps"].append(main.get("temp", 0.0))
            daily[date]["humidities"].append(main.get("humidity", 0))
            daily[date]["winds"].append(wind.get("speed", 0.0))
            # Pick midday icon/condition or last one
            if "12:00" in dt_txt or not daily[date]["condition"]:
                daily[date]["condition"] = weather.get("description", "").title()
                daily[date]["icon"] = weather.get("icon", "")

        forecast_list = []
        for date in sorted(daily.keys())[:5]:
            d = daily[date]
            forecast_list.append({
                "date": date,
                "temp_min": round(min(d["temps"]), 1) if d["temps"] else 0.0,
                "temp_max": round(max(d["temps"]), 1) if d["temps"] else 0.0,
                "humidity": round(sum(d["humidities"]) / len(d["humidities"])) if d["humidities"] else 0,
                "wind_speed": round(sum(d["winds"]) / len(d["winds"]), 1) if d["winds"] else 0.0,
                "condition": d["condition"],
                "icon": d["icon"],
            })

        return {"location": city, "forecast": forecast_list}

    # ---- Geocoding ----

    async def geocode(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """Geocode a city name to coordinates via OpenWeatherMap Geo API."""
        client = await self._get_client()
        url = "https://api.openweathermap.org/geo/1.0/direct"
        params = {"q": query, "limit": limit, "appid": self._settings.weather_api_key}
        logger.info("Geocoding query: %s", query)
        try:
            response = await client.get(url, params=params)
            response.raise_for_status()
            results = response.json()
            return [
                {
                    "name": r.get("name", ""),
                    "lat": r.get("lat", 0.0),
                    "lon": r.get("lon", 0.0),
                    "country": r.get("country", ""),
                    "state": r.get("state", ""),
                }
                for r in results
            ]
        except Exception as e:
            logger.error("Geocoding error: %s", str(e))
            raise WeatherAPIError("Geocoding service unavailable")

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._http_client:
            await self._http_client.aclose()
