"""Database connection, engine configuration, and session management using SQLAlchemy."""

import time
import logging
from typing import Generator, Dict, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy Engine
engine = create_engine(
    settings.sync_database_url,
    pool_pre_ping=True,  # Automatically check connections before using them
    pool_size=10,
    max_overflow=20,
    echo=False,  # Set to True if verbose SQL logging is desired
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """Dependency for obtaining database sessions per request.

    Yields:
        Session: Active SQLAlchemy database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection() -> Dict[str, Any]:
    """Test and verify the PostgreSQL database connection.

    Returns:
        Dict[str, Any]: Status info including connection success, PostgreSQL version, and latency.
    """
    start_time = time.perf_counter()
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version();"))
            db_version = result.scalar()
            latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "connected": True,
                "database": settings.DB_NAME,
                "server_version": db_version,
                "latency_ms": latency_ms,
                "status": "healthy",
            }
    except Exception as exc:
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.error("Database connection failure: %s", exc)
        return {
            "connected": False,
            "database": settings.DB_NAME,
            "server_version": None,
            "latency_ms": latency_ms,
            "status": "unhealthy",
            "error": str(exc),
        }
