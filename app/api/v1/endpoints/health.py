"""Health check and diagnostic endpoints."""

from fastapi import APIRouter, status
from app.core.config import settings
from app.core.database import check_db_connection
from app.schemas.health import HealthCheckResponse, DatabaseHealthResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="Application Health Check",
    description="Returns the health status of the application and validates PostgreSQL connectivity.",
    tags=["Health & Diagnostics"],
)
def get_health() -> HealthCheckResponse:
    """Check application and database health."""
    db_status = check_db_connection()
    app_status = "healthy" if db_status.get("connected") else "degraded"

    return HealthCheckResponse(
        project_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        environment=settings.ENVIRONMENT,
        status=app_status,
        database=DatabaseHealthResponse(**db_status),
    )


@router.get(
    "/health/db",
    response_model=DatabaseHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="PostgreSQL Database Health Check",
    description="Tests PostgreSQL connection directly and returns database version, response latency, and status.",
    tags=["Health & Diagnostics"],
)
def get_db_health() -> DatabaseHealthResponse:
    """Check PostgreSQL database connection status specifically."""
    db_status = check_db_connection()
    return DatabaseHealthResponse(**db_status)
