"""Integration tests for API endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


class TestHealthEndpoint:
    """Test health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, async_client: AsyncClient) -> None:
        response = await async_client.get("/api/v1/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"
        assert "environment" in data


class TestWeatherEndpoint:
    """Test weather API endpoint."""

    @pytest.mark.asyncio
    async def test_get_weather_success(self, async_client: AsyncClient) -> None:
        """Should return weather data for valid coordinates."""
        response = await async_client.get(
            "/api/v1/weather/current",
            params={"lat": 3.14, "lon": 101.69},
        )

        assert response.status_code == 200
        data = response.json()
        assert "location" in data
        assert "temperature" in data
        assert "humidity" in data
        assert "wind_speed" in data
        assert "condition" in data
        assert "sunrise" in data
        assert "sunset" in data
        assert "visibility" in data

    @pytest.mark.asyncio
    async def test_get_weather_invalid_lat(self, async_client: AsyncClient) -> None:
        """Should return 422 for lat > 90."""
        response = await async_client.get(
            "/api/v1/weather/current",
            params={"lat": 91.0, "lon": 101.69},
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_weather_invalid_lon(self, async_client: AsyncClient) -> None:
        """Should return 422 for lon > 180."""
        response = await async_client.get(
            "/api/v1/weather/current",
            params={"lat": 3.14, "lon": 181.0},
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_weather_missing_params(self, async_client: AsyncClient) -> None:
        """Should return 422 when params are missing."""
        response = await async_client.get("/api/v1/weather/current")

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_weather_negative_coords(self, async_client: AsyncClient) -> None:
        """Should accept valid negative coordinates."""
        response = await async_client.get(
            "/api/v1/weather/current",
            params={"lat": -33.87, "lon": -151.21},
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_weather_boundary_coords(self, async_client: AsyncClient) -> None:
        """Should accept boundary coordinates (-90/90, -180/180)."""
        response = await async_client.get(
            "/api/v1/weather/current",
            params={"lat": 90.0, "lon": 180.0},
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_security_headers_present(self, async_client: AsyncClient) -> None:
        """Should include security headers in response."""
        response = await async_client.get("/api/v1/health")

        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"
        assert "Strict-Transport-Security" in response.headers


class TestForecastEndpoint:
    """Test the 5-day forecast endpoint."""

    @pytest.mark.asyncio
    async def test_get_forecast_success(self, async_client: AsyncClient) -> None:
        """Should return forecast for valid coordinates."""
        response = await async_client.get(
            "/api/v1/weather/forecast",
            params={"lat": 3.14, "lon": 101.69},
        )

        assert response.status_code == 200
        data = response.json()
        assert "location" in data
        assert "forecast" in data
        assert isinstance(data["forecast"], list)

    @pytest.mark.asyncio
    async def test_get_forecast_invalid_coords(self, async_client: AsyncClient) -> None:
        """Should return 422 for invalid coordinates."""
        response = await async_client.get(
            "/api/v1/weather/forecast",
            params={"lat": 100.0, "lon": 101.69},
        )

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_forecast_missing_params(self, async_client: AsyncClient) -> None:
        """Should return 422 when params are missing."""
        response = await async_client.get("/api/v1/weather/forecast")

        assert response.status_code == 422


class TestSearchEndpoint:
    """Test the city search (geocoding) endpoint."""

    @pytest.mark.asyncio
    async def test_search_city_success(self, async_client: AsyncClient) -> None:
        """Should return geocoding results for valid query."""
        response = await async_client.get(
            "/api/v1/weather/search",
            params={"q": "London"},
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert "name" in data[0]
        assert "lat" in data[0]
        assert "lon" in data[0]
        assert "country" in data[0]

    @pytest.mark.asyncio
    async def test_search_city_missing_query(self, async_client: AsyncClient) -> None:
        """Should return 422 when query is missing."""
        response = await async_client.get("/api/v1/weather/search")

        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_search_city_too_short_query(self, async_client: AsyncClient) -> None:
        """Should return 422 when query is too short."""
        response = await async_client.get(
            "/api/v1/weather/search",
            params={"q": "a"},
        )

        assert response.status_code == 422
