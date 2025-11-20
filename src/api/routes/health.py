"""Health check endpoints."""

from fastapi import APIRouter
from datetime import datetime

from src.config import settings
from src.observability.metrics import get_metrics_summary

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint.

    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": settings.environment,
    }


@router.get("/metrics")
async def get_metrics():
    """Get platform metrics.

    Returns:
        Metrics summary
    """
    return {
        "metrics": get_metrics_summary(),
        "timestamp": datetime.now().isoformat(),
    }
