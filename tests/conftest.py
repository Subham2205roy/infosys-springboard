"""Pytest fixtures for testing FastAPI and database operations."""

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from sqlalchemy import func
from app.main import app
from app.core.database import SessionLocal, engine
from app.models.base import Base
from app.models.user import User
from app.models.billing import (
    Plan,
    Customer,
    Subscription,
    BillingCycle,
    Invoice,
    InvoiceLineItem,
    Payment,
    AuditLog,
)


def _max_id(session: Session, model) -> int:
    return session.query(func.coalesce(func.max(model.id), 0)).scalar() or 0


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Ensure database tables exist before tests and clean up test-created rows afterwards."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        watermarks = {
            "payment": _max_id(db, Payment),
            "line_item": _max_id(db, InvoiceLineItem),
            "invoice": _max_id(db, Invoice),
            "cycle": _max_id(db, BillingCycle),
            "sub": _max_id(db, Subscription),
            "customer": _max_id(db, Customer),
            "plan": _max_id(db, Plan),
            "user": _max_id(db, User),
            "audit": _max_id(db, AuditLog),
        }
    finally:
        db.close()

    yield

    cleanup_db = SessionLocal()
    try:
        cleanup_db.query(Payment).filter(Payment.id > watermarks["payment"]).delete(synchronize_session=False)
        cleanup_db.query(InvoiceLineItem).filter(InvoiceLineItem.id > watermarks["line_item"]).delete(synchronize_session=False)
        cleanup_db.query(Invoice).filter(Invoice.id > watermarks["invoice"]).delete(synchronize_session=False)
        cleanup_db.query(BillingCycle).filter(BillingCycle.id > watermarks["cycle"]).delete(synchronize_session=False)
        cleanup_db.query(Subscription).filter(Subscription.id > watermarks["sub"]).delete(synchronize_session=False)
        cleanup_db.query(Customer).filter(Customer.id > watermarks["customer"]).delete(synchronize_session=False)
        cleanup_db.query(Plan).filter(Plan.id > watermarks["plan"]).delete(synchronize_session=False)
        cleanup_db.query(User).filter(User.id > watermarks["user"]).delete(synchronize_session=False)
        cleanup_db.query(AuditLog).filter(AuditLog.id > watermarks["audit"]).delete(synchronize_session=False)
        cleanup_db.commit()
    finally:
        cleanup_db.close()


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Provide a database session fixture."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    """TestClient fixture with application lifespan."""
    with TestClient(app) as test_client:
        yield test_client
