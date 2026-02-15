"""FastAPI application entry point.

Bootstraps the application with:
- Structured logging
- Middleware (CORS, security headers, request logging)
- Exception handlers
- Rate limiting
- Lifespan events (startup/shutdown for cache & HTTP clients)
- Route registration
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.adapters.weather_api import WeatherAPIAdapter
from app.controllers import health_controller, weather_controller
from app.core.cache import cache_client
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.core.middleware import register_exception_handlers, register_middleware
from app.services.weather_service import WeatherService

# Initialize logging early
setup_logging()

settings = get_settings()

# Rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
    """Manage startup / shutdown lifecycle."""
    # --- Startup ---
    adapter = WeatherAPIAdapter()
    await cache_client.connect()
    application.state.weather_service = WeatherService(adapter=adapter, cache=cache_client)
    application.state.weather_adapter = adapter

    yield

    # --- Shutdown ---
    await adapter.close()
    await cache_client.disconnect()


# Create FastAPI app
app = FastAPI(
    title="Weather Intelligence Platform",
    description="Production-grade weather API with caching, circuit breaker, and resilience",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if not settings.is_production else None,
    redoc_url="/redoc" if not settings.is_production else None,
)

# Rate limiter state
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(_request: Request, _exc: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"error": "Rate limit exceeded, please slow down"},
    )


# Register middleware and exception handlers
register_middleware(app)
register_exception_handlers(app)

# Register routers
app.include_router(weather_controller.router)
app.include_router(health_controller.router)
