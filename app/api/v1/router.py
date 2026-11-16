"""Main API v1 router consolidating all endpoint sub-routers."""

from fastapi import APIRouter
from app.api.v1.endpoints import health, items

api_router = APIRouter()

# Include health routes
api_router.include_router(health.router)

# Include items CRUD routes
api_router.include_router(items.router)
