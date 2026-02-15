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
}


@pytest.fixture
def sample_weather() -> dict:
    return SAMPLE_WEATHER.copy()


@pytest.fixture
def sample_owm_response() -> dict:
    return SAMPLE_OWM_RESPONSE.copy()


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
    return adapter


@pytest.fixture
def weather_service(mock_adapter: AsyncMock, mock_cache: AsyncMock) -> WeatherService:
    return WeatherService(adapter=mock_adapter, cache=mock_cache)


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client for integration tests."""
    # Override service with mocked dependencies
    mock_adapter = AsyncMock(spec=WeatherAPIAdapter)
    mock_adapter.fetch_weather.return_value = SAMPLE_WEATHER.copy()
    mock_cache = AsyncMock(spec=CacheClient)
    mock_cache.get.return_value = None

    app.state.weather_service = WeatherService(adapter=mock_adapter, cache=mock_cache)
    app.state.weather_adapter = mock_adapter

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
