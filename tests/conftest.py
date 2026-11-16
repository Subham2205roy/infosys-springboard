"""Pytest fixtures for testing FastAPI and database operations."""

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.core.database import SessionLocal, engine
from app.models.base import Base


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Ensure database tables exist before running test suite."""
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup if needed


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
