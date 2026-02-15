"""Unit tests for WeatherAPIAdapter."""

from __future__ import annotations

import httpx
import pytest
import respx

from app.adapters.weather_api import WeatherAPIAdapter
from app.core.exceptions import WeatherAPIError, WeatherAPITimeoutError


class TestWeatherAPIAdapter:
    """Test suite for the weather API adapter."""

    @pytest.fixture
    def adapter(self) -> WeatherAPIAdapter:
        client = httpx.AsyncClient()
        return WeatherAPIAdapter(http_client=client)

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_weather_success(
        self, adapter: WeatherAPIAdapter, sample_owm_response: dict
    ) -> None:
        """Should parse OWM response correctly."""
        respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
            return_value=httpx.Response(200, json=sample_owm_response)
        )

        result = await adapter.fetch_weather(3.14, 101.69)

        assert result["location"] == "Kuala Lumpur"
        assert result["temperature"] == 30.0
        assert result["humidity"] == 78
        assert result["wind_speed"] == 10.0
        assert result["condition"] == "Cloudy"
        assert result["icon"] == "04d"

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_weather_http_error(self, adapter: WeatherAPIAdapter) -> None:
        """Should raise WeatherAPIError on HTTP 500."""
        respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
            return_value=httpx.Response(500, json={"message": "Internal error"})
        )

        with pytest.raises(WeatherAPIError):
            await adapter.fetch_weather(3.14, 101.69)

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_weather_timeout(self, adapter: WeatherAPIAdapter) -> None:
        """Should raise WeatherAPITimeoutError on timeout."""
        respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
            side_effect=httpx.ReadTimeout("timeout")
        )

        with pytest.raises((WeatherAPITimeoutError, WeatherAPIError)):
            await adapter.fetch_weather(3.14, 101.69)

    def test_parse_response(self, sample_owm_response: dict) -> None:
        """Should correctly normalize raw OWM response."""
        result = WeatherAPIAdapter._parse_response(sample_owm_response)

        assert result["location"] == "Kuala Lumpur"
        assert result["temperature"] == 30.0
        assert result["feels_like"] == 32.0
        assert result["pressure"] == 1013

    def test_parse_response_missing_fields(self) -> None:
        """Should handle missing fields gracefully."""
        raw = {"name": "Unknown City", "main": {}, "wind": {}, "weather": [{}]}
        result = WeatherAPIAdapter._parse_response(raw)

        assert result["location"] == "Unknown City"
        assert result["temperature"] == 0.0
        assert result["condition"] == "Unknown"
