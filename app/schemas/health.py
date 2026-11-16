"""Schemas for service and database health check endpoints."""

from typing import Optional
from pydantic import BaseModel, Field


class DatabaseHealthResponse(BaseModel):
    """Schema representing PostgreSQL database health status."""
    connected: bool = Field(..., description="Whether the connection to PostgreSQL is active")
    database: str = Field(..., description="Database name")
    server_version: Optional[str] = Field(None, description="PostgreSQL server version string")
    latency_ms: float = Field(..., description="Query response time in milliseconds")
    status: str = Field(..., description="Overall database health status ('healthy' or 'unhealthy')")
    error: Optional[str] = Field(None, description="Error message if connection failed")


class HealthCheckResponse(BaseModel):
    """Schema representing general application health status."""
    project_name: str = Field(..., description="Application project name")
    version: str = Field(..., description="Application version")
    environment: str = Field(..., description="Current deployment environment")
    status: str = Field(..., description="Application operational status")
    database: DatabaseHealthResponse = Field(..., description="PostgreSQL connectivity details")
