"""Main API v1 router consolidating all endpoint sub-routers."""

from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    items,
    plans,
    subscriptions,
    payments,
    auth,
    invoices_ui,
    web_ui,
    dashboard_ui,
    audit_history,
)

api_router = APIRouter()

# Include health routes
api_router.include_router(health.router)

# Include items CRUD routes
api_router.include_router(items.router)

# Include plans routes
api_router.include_router(plans.router)

# Include customer & subscription routes
api_router.include_router(subscriptions.router)

# Include payment gateway & webhook routes
api_router.include_router(payments.router)

# Include User Auth routes (REST & HTML Pages)
api_router.include_router(auth.router)

# Include Invoices UI Dashboard
api_router.include_router(invoices_ui.router)

# Include Plans, Customers, and Subscriptions UI Dashboards
api_router.include_router(web_ui.router)

# Include Unified Command Center Dashboard
api_router.include_router(dashboard_ui.router)

# Include Milestone 3: Audit Log Viewer & Billing History
api_router.include_router(audit_history.router)
