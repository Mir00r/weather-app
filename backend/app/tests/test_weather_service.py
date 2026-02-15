"""Unit tests for WeatherService."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from app.core.exceptions import WeatherAPIError
from app.models.schemas import ForecastResponse, GeocodingResult, WeatherResponse
from app.services.weather_service import WeatherService


class TestWeatherService:
    """Test suite for the weather service layer."""

    @pytest.mark.asyncio
    async def test_get_current_weather_cache_miss(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
    ) -> None:
        """Should call adapter and cache result on cache miss."""
        result = await weather_service.get_current_weather(3.14, 101.69)

        assert isinstance(result, WeatherResponse)
        assert result.location == "Kuala Lumpur"
        assert result.temperature == 30.0
        assert result.humidity == 78
        mock_adapter.fetch_weather.assert_awaited_once_with(3.14, 101.69)
        mock_cache.set.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_get_current_weather_cache_hit(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
        sample_weather: dict,
    ) -> None:
        """Should return cached data without calling adapter."""
        mock_cache.get.return_value = sample_weather

        result = await weather_service.get_current_weather(3.14, 101.69)

        assert isinstance(result, WeatherResponse)
        assert result.location == "Kuala Lumpur"
        mock_adapter.fetch_weather.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_get_current_weather_api_error_propagates(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
    ) -> None:
        """Should propagate WeatherAPIError from adapter."""
        mock_adapter.fetch_weather.side_effect = WeatherAPIError("API down")

        with pytest.raises(WeatherAPIError, match="API down"):
            await weather_service.get_current_weather(3.14, 101.69)

    @pytest.mark.asyncio
    async def test_get_current_weather_stores_in_cache(
        self,
        weather_service: WeatherService,
        mock_cache: AsyncMock,
    ) -> None:
        """Should store fetched weather data in cache."""
        await weather_service.get_current_weather(3.14, 101.69)

        mock_cache.set.assert_awaited_once()
        call_args = mock_cache.set.call_args
        assert "weather:3.14:101.69" == call_args[0][0]


class TestForecastService:
    """Test suite for the forecast service methods."""

    @pytest.mark.asyncio
    async def test_get_forecast_cache_miss(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
    ) -> None:
        """Should call adapter and cache result for forecast."""
        result = await weather_service.get_forecast(3.14, 101.69)

        assert isinstance(result, ForecastResponse)
        assert result.location == "Kuala Lumpur"
        assert len(result.forecast) == 2
        mock_adapter.fetch_forecast.assert_awaited_once_with(3.14, 101.69)
        mock_cache.set.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_get_forecast_cache_hit(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
        sample_forecast: dict,
    ) -> None:
        """Should return cached forecast without calling adapter."""
        mock_cache.get.return_value = sample_forecast

        result = await weather_service.get_forecast(3.14, 101.69)

        assert isinstance(result, ForecastResponse)
        assert result.location == "Kuala Lumpur"
        mock_adapter.fetch_forecast.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_get_forecast_api_error_propagates(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
    ) -> None:
        """Should propagate WeatherAPIError from adapter."""
        mock_adapter.fetch_forecast.side_effect = WeatherAPIError("API down")

        with pytest.raises(WeatherAPIError, match="API down"):
            await weather_service.get_forecast(3.14, 101.69)


class TestSearchService:
    """Test suite for the city search (geocoding) service methods."""

    @pytest.mark.asyncio
    async def test_search_city_cache_miss(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
    ) -> None:
        """Should call adapter and cache result for geocoding."""
        result = await weather_service.search_city("London")

        assert len(result) == 1
        assert isinstance(result[0], GeocodingResult)
        assert result[0].name == "London"
        assert result[0].country == "GB"
        mock_adapter.geocode.assert_awaited_once_with("London")
        mock_cache.set.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_search_city_cache_hit(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
        sample_geocoding: list,
    ) -> None:
        """Should return cached geocoding results."""
        mock_cache.get.return_value = sample_geocoding

        result = await weather_service.search_city("London")

        assert len(result) == 1
        assert result[0].name == "London"
        mock_adapter.geocode.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_search_city_empty_result(
        self,
        weather_service: WeatherService,
        mock_adapter: AsyncMock,
        mock_cache: AsyncMock,
    ) -> None:
        """Should return empty list when no matches."""
        mock_adapter.geocode.return_value = []

        result = await weather_service.search_city("xyznonexistent")

        assert result == []
        # Should NOT cache empty results
        mock_cache.set.assert_not_awaited()
