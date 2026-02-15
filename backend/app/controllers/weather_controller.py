"""Weather controller — HTTP endpoint definitions."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Query

from app.models.schemas import (
    ErrorResponse,
    ForecastResponse,
    GeocodingResult,
    WeatherQuery,
    WeatherResponse,
)
from app.services.weather_service import WeatherService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["weather"])


def get_weather_service() -> WeatherService:
    """Dependency injection — resolved at app startup via app.state."""
    from app.main import app  # deferred import to avoid circular

    return app.state.weather_service


@router.get(
    "/weather/current",
    response_model=WeatherResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid coordinates"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        502: {"model": ErrorResponse, "description": "Weather service error"},
        503: {"model": ErrorResponse, "description": "Circuit breaker open"},
        504: {"model": ErrorResponse, "description": "Weather API timeout"},
    },
    summary="Get current weather",
    description="Retrieve current weather data for the given latitude and longitude.",
)
async def get_current_weather(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude"),
    service: WeatherService = Depends(get_weather_service),
) -> WeatherResponse:
    """Fetch current weather for the specified coordinates."""
    query = WeatherQuery(lat=lat, lon=lon)
    logger.info("Weather request: lat=%s lon=%s", query.lat, query.lon)
    return await service.get_current_weather(query.lat, query.lon)


@router.get(
    "/weather/forecast",
    response_model=ForecastResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid coordinates"},
        502: {"model": ErrorResponse, "description": "Weather service error"},
    },
    summary="Get 5-day forecast",
    description="Retrieve a 5-day daily weather forecast for the given coordinates.",
)
async def get_forecast(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude"),
    service: WeatherService = Depends(get_weather_service),
) -> ForecastResponse:
    """Fetch 5-day forecast for the specified coordinates."""
    query = WeatherQuery(lat=lat, lon=lon)
    logger.info("Forecast request: lat=%s lon=%s", query.lat, query.lon)
    return await service.get_forecast(query.lat, query.lon)


@router.get(
    "/weather/search",
    response_model=list[GeocodingResult],
    responses={
        502: {"model": ErrorResponse, "description": "Geocoding service error"},
    },
    summary="Search city",
    description="Search for a city by name and return coordinates for weather lookup.",
)
async def search_city(
    q: str = Query(..., min_length=2, max_length=100, description="City name"),
    service: WeatherService = Depends(get_weather_service),
) -> list[GeocodingResult]:
    """Search for cities by name."""
    logger.info("City search: %s", q)
    return await service.search_city(q)
