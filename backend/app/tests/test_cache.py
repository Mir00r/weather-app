"""Unit tests for cache client."""

from __future__ import annotations

import pytest

from app.core.cache import CacheClient


class TestCacheClient:
    """Test cache key generation and basic logic."""

    def test_make_weather_key(self) -> None:
        """Should generate a deterministic cache key rounded to 2 decimals."""
        key = CacheClient.make_weather_key(3.13901, 101.68685)
        assert key == "weather:3.14:101.69"

    def test_make_weather_key_negative(self) -> None:
        key = CacheClient.make_weather_key(-33.8688, 151.2093)
        assert key == "weather:-33.87:151.21"

    def test_make_weather_key_zero(self) -> None:
        key = CacheClient.make_weather_key(0.0, 0.0)
        assert key == "weather:0.0:0.0"
