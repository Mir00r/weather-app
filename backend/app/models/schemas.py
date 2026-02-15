"""Pydantic models / schemas for weather data."""

from __future__ import annotations

from pydantic import BaseModel, Field


class WeatherResponse(BaseModel):
    """Weather data returned to the client."""

    location: str = Field(..., description="Location name", examples=["Kuala Lumpur"])
    temperature: float = Field(..., description="Temperature in Celsius", examples=[30.0])
    humidity: int = Field(..., description="Humidity percentage", ge=0, le=100, examples=[78])
    wind_speed: float = Field(..., description="Wind speed in m/s", ge=0, examples=[10.0])
    condition: str = Field(..., description="Weather condition", examples=["Cloudy"])
    icon: str = Field("", description="Weather icon code", examples=["04d"])
    feels_like: float = Field(0.0, description="Feels like temperature in Celsius", examples=[32.0])
    pressure: int = Field(0, description="Atmospheric pressure in hPa", examples=[1013])
    sunrise: int = Field(0, description="Sunrise UTC timestamp", examples=[1700000000])
    sunset: int = Field(0, description="Sunset UTC timestamp", examples=[1700040000])
    visibility: int = Field(0, description="Visibility in metres", examples=[10000])


class ForecastDay(BaseModel):
    """Single day in a 5-day forecast."""

    date: str = Field(..., description="ISO date string", examples=["2026-02-16"])
    temp_min: float = Field(..., description="Minimum temperature °C", examples=[24.0])
    temp_max: float = Field(..., description="Maximum temperature °C", examples=[32.0])
    humidity: int = Field(..., ge=0, le=100, examples=[75])
    wind_speed: float = Field(..., ge=0, examples=[8.0])
    condition: str = Field(..., examples=["Rain"])
    icon: str = Field("", examples=["10d"])


class ForecastResponse(BaseModel):
    """5-day weather forecast."""

    location: str = Field(..., examples=["Kuala Lumpur"])
    forecast: list[ForecastDay] = Field(..., description="Daily forecast entries")


class GeocodingResult(BaseModel):
    """A single geocoding result (city lookup)."""

    name: str = Field(..., examples=["Kuala Lumpur"])
    lat: float = Field(..., examples=[3.1390])
    lon: float = Field(..., examples=[101.6869])
    country: str = Field("", examples=["MY"])
    state: str = Field("", examples=["Kuala Lumpur"])


class WeatherQuery(BaseModel):
    """Validated query parameters for weather endpoint."""

    lat: float = Field(..., ge=-90, le=90, description="Latitude", examples=[3.1390])
    lon: float = Field(..., ge=-180, le=180, description="Longitude", examples=[101.6869])


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str = Field(..., description="Error message", examples=["Weather service unavailable"])


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., examples=["healthy"])
    version: str = Field(..., examples=["1.0.0"])
    environment: str = Field(..., examples=["development"])
