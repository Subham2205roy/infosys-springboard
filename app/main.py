"""FastAPI application initialization, middleware, lifecycle events, and OpenAPI docs configuration."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict, Any

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import engine, check_db_connection
from app.models.base import Base
import app.models  # Ensure all models are registered with Base.metadata
from app.api.v1.router import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("fastapi_app")

# OpenAPI Tags Metadata for rich documentation
TAGS_METADATA = [
    {
        "name": "General",
        "description": "General root information and service discovery endpoints.",
    },
    {
        "name": "Health & Diagnostics",
        "description": "Health checks verifying application state and PostgreSQL database connectivity.",
    },
    {
        "name": "Items",
        "description": "Demonstration CRUD endpoints interacting with PostgreSQL via SQLAlchemy ORM.",
    },
]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for application startup and shutdown events."""
    logger.info("Initializing application startup...")

    # Verify PostgreSQL connectivity on startup
    db_status = check_db_connection()
    if db_status.get("connected"):
        logger.info(
            "Successfully connected to PostgreSQL database '%s'. Version: %s",
            db_status.get("database"),
            db_status.get("server_version"),
        )
        # Create database tables if they do not exist
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables verified/created successfully.")
        except Exception as e:
            logger.error("Error creating database tables: %s", e)
    else:
        logger.error(
            "Failed to connect to PostgreSQL database: %s",
            db_status.get("error"),
        )

    yield

    logger.info("Application shutting down. Disposing database engine...")
    engine.dispose()
    logger.info("Database connections closed.")


def create_application() -> FastAPI:
    """Factory function to build and configure the FastAPI application."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version=settings.VERSION,
        openapi_tags=TAGS_METADATA,
        docs_url=settings.DOCS_URL,
        redoc_url=settings.REDOC_URL,
        openapi_url=settings.OPENAPI_URL,
        swagger_ui_parameters={
            "defaultModelsExpandDepth": 1,
            "displayRequestDuration": True,
            "filter": True,
        },
        contact={
            "name": "Infosys Springboard Engineering Team",
            "email": "support@example.com",
        },
        license_info={
            "name": "MIT License",
            "url": "https://opensource.org/licenses/MIT",
        },
        lifespan=lifespan,
    )

    # Configure CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API Routers
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    # Root Endpoint
    @app.get(
        "/",
        tags=["General"],
        summary="API Root Information",
        description="Returns basic information about the API and links to documentation.",
        status_code=status.HTTP_200_OK,
    )
    def root() -> Dict[str, Any]:
        return {
            "message": "Welcome to Infosys Springboard FastAPI Backend",
            "version": settings.VERSION,
            "environment": settings.ENVIRONMENT,
            "documentation": {
                "swagger_ui": settings.DOCS_URL,
                "redoc": settings.REDOC_URL,
                "openapi_json": settings.OPENAPI_URL,
            },
            "endpoints": {
                "health": f"{settings.API_V1_PREFIX}/health",
                "database_health": f"{settings.API_V1_PREFIX}/health/db",
                "items": f"{settings.API_V1_PREFIX}/items",
            },
        }

    return app


app = create_application()
