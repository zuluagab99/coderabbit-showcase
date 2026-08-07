"""Liveness endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from app import __version__
from app.models import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Provide the application's current version as a health response.
    
    Returns:
    	HealthResponse: The health response containing the application version.
    """
    return HealthResponse(version=__version__)
