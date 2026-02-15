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
        assert result["sunrise"] == 1700000000
        assert result["sunset"] == 1700040000
        assert result["visibility"] == 10000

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
        assert result["sunrise"] == 1700000000
        assert result["sunset"] == 1700040000
        assert result["visibility"] == 10000

    def test_parse_response_missing_fields(self) -> None:
        """Should handle missing fields gracefully."""
        raw = {"name": "Unknown City", "main": {}, "wind": {}, "weather": [{}]}
        result = WeatherAPIAdapter._parse_response(raw)

        assert result["location"] == "Unknown City"
        assert result["temperature"] == 0.0
        assert result["condition"] == "Unknown"
        assert result["sunrise"] == 0
        assert result["sunset"] == 0
        assert result["visibility"] == 0


class TestForecastAdapter:
    """Test suite for forecast API methods."""

    @pytest.fixture
    def adapter(self) -> WeatherAPIAdapter:
        client = httpx.AsyncClient()
        return WeatherAPIAdapter(http_client=client)

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_forecast_success(
        self, adapter: WeatherAPIAdapter, sample_owm_forecast_response: dict
    ) -> None:
        """Should fetch and parse forecast correctly."""
        respx.get("https://api.openweathermap.org/data/2.5/forecast").mock(
            return_value=httpx.Response(200, json=sample_owm_forecast_response)
        )

        result = await adapter.fetch_forecast(3.14, 101.69)

        assert result["location"] == "Kuala Lumpur"
        assert len(result["forecast"]) == 2
        day1 = result["forecast"][0]
        assert day1["date"] == "2026-02-16"
        assert day1["temp_min"] == 26.0
        assert day1["temp_max"] == 32.0
        assert day1["condition"] == "Moderate Rain"

    def test_parse_forecast(self, sample_owm_forecast_response: dict) -> None:
        """Should aggregate 3-hourly data into daily summaries."""
        result = WeatherAPIAdapter._parse_forecast(sample_owm_forecast_response)

        assert result["location"] == "Kuala Lumpur"
        forecast = result["forecast"]
        assert len(forecast) == 2
        # First day has two entries
        assert forecast[0]["temp_min"] == 26.0
        assert forecast[0]["temp_max"] == 32.0
        # Second day has one entry
        assert forecast[1]["date"] == "2026-02-17"

    def test_parse_forecast_empty_list(self) -> None:
        """Should handle empty forecast list."""
        raw = {"city": {"name": "Test"}, "list": []}
        result = WeatherAPIAdapter._parse_forecast(raw)
        assert result["location"] == "Test"
        assert result["forecast"] == []

    @pytest.mark.asyncio
    @respx.mock
    async def test_fetch_forecast_http_error(self, adapter: WeatherAPIAdapter) -> None:
        """Should raise WeatherAPIError on HTTP error."""
        respx.get("https://api.openweathermap.org/data/2.5/forecast").mock(
            return_value=httpx.Response(500, json={"message": "error"})
        )

        with pytest.raises(WeatherAPIError):
            await adapter.fetch_forecast(3.14, 101.69)


class TestGeocodingAdapter:
    """Test suite for geocoding API methods."""

    @pytest.fixture
    def adapter(self) -> WeatherAPIAdapter:
        client = httpx.AsyncClient()
        return WeatherAPIAdapter(http_client=client)

    @pytest.mark.asyncio
    @respx.mock
    async def test_geocode_success(self, adapter: WeatherAPIAdapter) -> None:
        """Should return geocoding results."""
        mock_response = [
            {"name": "London", "lat": 51.5074, "lon": -0.1278, "country": "GB", "state": "England"},
            {"name": "London", "lat": 42.9834, "lon": -81.2497, "country": "CA", "state": "Ontario"},
        ]
        respx.get("https://api.openweathermap.org/geo/1.0/direct").mock(
            return_value=httpx.Response(200, json=mock_response)
        )

        result = await adapter.geocode("London")

        assert len(result) == 2
        assert result[0]["name"] == "London"
        assert result[0]["country"] == "GB"
        assert result[1]["country"] == "CA"

    @pytest.mark.asyncio
    @respx.mock
    async def test_geocode_empty_result(self, adapter: WeatherAPIAdapter) -> None:
        """Should return empty list for no matches."""
        respx.get("https://api.openweathermap.org/geo/1.0/direct").mock(
            return_value=httpx.Response(200, json=[])
        )

        result = await adapter.geocode("xyznonexistent")
        assert result == []

    @pytest.mark.asyncio
    @respx.mock
    async def test_geocode_api_error(self, adapter: WeatherAPIAdapter) -> None:
        """Should raise WeatherAPIError on failure."""
        respx.get("https://api.openweathermap.org/geo/1.0/direct").mock(
            return_value=httpx.Response(500, json={"message": "error"})
        )

        with pytest.raises(WeatherAPIError, match="Geocoding service unavailable"):
            await adapter.geocode("London")
