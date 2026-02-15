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
