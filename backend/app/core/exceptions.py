"""Custom exception classes for the Weather App."""

from __future__ import annotations


class WeatherAppError(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str = "An unexpected error occurred", status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class WeatherAPIError(WeatherAppError):
    """External weather API returned an error."""

    def __init__(self, message: str = "Weather service unavailable"):
        super().__init__(message=message, status_code=502)


class WeatherAPITimeoutError(WeatherAppError):
    """External weather API timed out."""

    def __init__(self, message: str = "Weather service request timed out"):
        super().__init__(message=message, status_code=504)


class CircuitBreakerOpenError(WeatherAppError):
    """Circuit breaker is open — service temporarily unavailable."""

    def __init__(self, message: str = "Service temporarily unavailable, please try later"):
        super().__init__(message=message, status_code=503)


class InvalidCoordinatesError(WeatherAppError):
    """Coordinates out of valid range."""

    def __init__(self, message: str = "Invalid coordinates provided"):
        super().__init__(message=message, status_code=400)


class RateLimitExceededError(WeatherAppError):
    """Client exceeded rate limit."""

    def __init__(self, message: str = "Rate limit exceeded, please slow down"):
        super().__init__(message=message, status_code=429)
