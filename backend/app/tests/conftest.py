"""Pytest configuration and shared fixtures."""

from __future__ import annotations

from typing import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.adapters.weather_api import WeatherAPIAdapter
from app.core.cache import CacheClient
from app.main import app
from app.services.weather_service import WeatherService


SAMPLE_WEATHER = {
    "location": "Kuala Lumpur",
    "temperature": 30.0,
    "humidity": 78,
    "wind_speed": 10.0,
    "condition": "Cloudy",
    "icon": "04d",
    "feels_like": 32.0,
    "pressure": 1013,
    "sunrise": 1700000000,
    "sunset": 1700040000,
    "visibility": 10000,
}

SAMPLE_OWM_RESPONSE = {
    "name": "Kuala Lumpur",
    "main": {
        "temp": 30.0,
        "humidity": 78,
        "feels_like": 32.0,
        "pressure": 1013,
    },
    "wind": {"speed": 10.0},
    "weather": [{"description": "cloudy", "icon": "04d"}],
    "sys": {"sunrise": 1700000000, "sunset": 1700040000},
    "visibility": 10000,
}

SAMPLE_FORECAST = {
    "location": "Kuala Lumpur",
    "forecast": [
        {
            "date": "2026-02-16",
            "temp_min": 24.0,
            "temp_max": 32.0,
            "humidity": 75,
            "wind_speed": 8.0,
            "condition": "Rain",
            "icon": "10d",
        },
        {
            "date": "2026-02-17",
            "temp_min": 25.0,
            "temp_max": 33.0,
            "humidity": 70,
            "wind_speed": 6.0,
            "condition": "Clouds",
            "icon": "04d",
        },
    ],
}

SAMPLE_OWM_FORECAST_RESPONSE = {
    "city": {"name": "Kuala Lumpur"},
    "list": [
        {
            "dt_txt": "2026-02-16 06:00:00",
            "main": {"temp": 26.0, "humidity": 80},
            "wind": {"speed": 7.0},
            "weather": [{"description": "light rain", "icon": "10d"}],
        },
        {
            "dt_txt": "2026-02-16 12:00:00",
            "main": {"temp": 32.0, "humidity": 70},
            "wind": {"speed": 9.0},
            "weather": [{"description": "moderate rain", "icon": "10d"}],
        },
        {
            "dt_txt": "2026-02-17 12:00:00",
            "main": {"temp": 33.0, "humidity": 65},
            "wind": {"speed": 6.0},
            "weather": [{"description": "overcast clouds", "icon": "04d"}],
        },
    ],
}

SAMPLE_GEOCODING = [
    {
        "name": "London",
        "lat": 51.5074,
        "lon": -0.1278,
        "country": "GB",
        "state": "England",
    },
]


@pytest.fixture
def sample_weather() -> dict:
    return SAMPLE_WEATHER.copy()


@pytest.fixture
def sample_owm_response() -> dict:
    return SAMPLE_OWM_RESPONSE.copy()


@pytest.fixture
def sample_forecast() -> dict:
    import copy
    return copy.deepcopy(SAMPLE_FORECAST)


@pytest.fixture
def sample_owm_forecast_response() -> dict:
    import copy
    return copy.deepcopy(SAMPLE_OWM_FORECAST_RESPONSE)


@pytest.fixture
def sample_geocoding() -> list[dict]:
    import copy
    return copy.deepcopy(SAMPLE_GEOCODING)


@pytest.fixture
def mock_cache() -> AsyncMock:
    cache = AsyncMock(spec=CacheClient)
    cache.get.return_value = None
    cache.set.return_value = None
    cache.make_weather_key = CacheClient.make_weather_key
    return cache


@pytest.fixture
def mock_adapter() -> AsyncMock:
    adapter = AsyncMock(spec=WeatherAPIAdapter)
    adapter.fetch_weather.return_value = SAMPLE_WEATHER.copy()
    adapter.fetch_forecast.return_value = SAMPLE_FORECAST.copy()
    adapter.geocode.return_value = SAMPLE_GEOCODING.copy()
    return adapter


@pytest.fixture
def weather_service(mock_adapter: AsyncMock, mock_cache: AsyncMock) -> WeatherService:
    return WeatherService(adapter=mock_adapter, cache=mock_cache)


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for integration tests."""
    import copy

    mock_adapter = AsyncMock(spec=WeatherAPIAdapter)
    mock_adapter.fetch_weather.return_value = SAMPLE_WEATHER.copy()
    mock_adapter.fetch_forecast.return_value = copy.deepcopy(SAMPLE_FORECAST)
    mock_adapter.geocode.return_value = copy.deepcopy(SAMPLE_GEOCODING)
    mock_cache = AsyncMock(spec=CacheClient)
    mock_cache.get.return_value = None

    app.state.weather_service = WeatherService(adapter=mock_adapter, cache=mock_cache)
    app.state.weather_adapter = mock_adapter

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
