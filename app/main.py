"""FastAPI application initialization, middleware, lifecycle events, and OpenAPI docs configuration."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Dict, Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

from app.core.config import settings
from app.core.database import engine, check_db_connection
from app.models.base import Base
import app.models  # Ensure all models are registered with Base.metadata
from app.api.v1.router import api_router
from app.api.v1.endpoints.auth import home_page, signup_page, signin_page
from app.api.v1.endpoints.invoices_ui import invoices_ui_page
from app.api.v1.endpoints.web_ui import plans_ui_page, customers_ui_page, subscriptions_ui_page
from app.api.v1.endpoints.dashboard_ui import dashboard_page

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("fastapi_app")

TAGS_METADATA = [
    {"name": "General", "description": "General root information and service discovery."},
    {"name": "User Authentication", "description": "JWT authentication, signup, signin, and home pages."},
    {"name": "Plans", "description": "Plan management APIs."},
    {"name": "Customers & Subscriptions", "description": "Customer and subscription management APIs."},
    {"name": "Payments & Webhooks", "description": "Payment simulation, webhooks, and PDF invoices."},
    {"name": "Invoices UI", "description": "Interactive Web UI for managing invoices."},
    {"name": "Web UI Dashboards", "description": "Interactive Web UI for plans, customers, and subscriptions."},
    {"name": "Health & Diagnostics", "description": "PostgreSQL database connectivity checks."},
]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Lifespan context manager for application startup and shutdown events."""
    logger.info("Initializing application startup...")

    db_status = check_db_connection()
    if db_status.get("connected"):
        logger.info(
            "Successfully connected to PostgreSQL database '%s'. Version: %s",
            db_status.get("database"),
            db_status.get("server_version"),
        )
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

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Dedicated Visual Web Pages
    app.add_api_route("/home", home_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/dashboard", dashboard_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/ui/dashboard", dashboard_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/signup", signup_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/signin", signin_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/login", signin_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)  # Alias for login
    app.add_api_route("/ui/invoices", invoices_ui_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/ui/plans", plans_ui_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/ui/customers", customers_ui_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)
    app.add_api_route("/ui/subscriptions", subscriptions_ui_page, methods=["GET"], include_in_schema=False, response_class=HTMLResponse)

    # Root Endpoint: Serves HTML Dashboard when requested in browser, JSON when requested via API client
    @app.get(
        "/",
        tags=["General"],
        summary="API Root Information / Visual Dashboard",
        description="Returns visual dashboard for browsers, or API discovery JSON for programmatic clients.",
        status_code=status.HTTP_200_OK,
    )
    def root(request: Request):
        accept_header = request.headers.get("accept", "")
        # If user is accessing via web browser (HTML request)
        if "text/html" in accept_header:
            return home_page()

        # If accessed via API client or test runner (JSON)
        return {
            "message": "Welcome to Infosys Springboard SaaS Billing Platform",
            "version": settings.VERSION,
            "environment": settings.ENVIRONMENT,
            "documentation": {
                "swagger_ui": settings.DOCS_URL,
                "redoc": settings.REDOC_URL,
                "openapi_json": settings.OPENAPI_URL,
            },
            "visual_dashboard": {
                "dashboard": "/dashboard",
                "home": "/home",
                "invoices_ui": "/ui/invoices",
                "plans_ui": "/ui/plans",
                "customers_ui": "/ui/customers",
                "subscriptions_ui": "/ui/subscriptions",
                "login": "/login",
                "signin": "/signin",
                "signup": "/signup",
            },
            "endpoints": {
                "health": f"{settings.API_V1_PREFIX}/health",
                "plans": f"{settings.API_V1_PREFIX}/plans",
                "customers": f"{settings.API_V1_PREFIX}/customers",
                "subscriptions": f"{settings.API_V1_PREFIX}/subscriptions",
                "invoices": f"{settings.API_V1_PREFIX}/invoices",
                "payments": f"{settings.API_V1_PREFIX}/payments",
            },
        }

    # Include Consolidated API Router
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    return app


app = create_application()
