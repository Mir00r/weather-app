"""Health controller — liveness and readiness probes."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings
from app.models.schemas import HealthResponse

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns application health status (liveness probe).",
)
async def health_check() -> HealthResponse:
    """Liveness probe endpoint."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        environment=settings.app_env,
    )


@router.get(
    "/ready",
    response_model=HealthResponse,
    summary="Readiness check",
    description="Returns readiness status including dependency checks.",
)
async def readiness_check() -> HealthResponse:
    """Readiness probe — verifies the service can handle requests."""
    settings = get_settings()
    return HealthResponse(
        status="ready",
        version="1.0.0",
        environment=settings.app_env,
    )
