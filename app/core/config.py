"""Application configuration settings loaded from environment variables (.env)."""

from typing import List, Optional
from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Project metadata
    PROJECT_NAME: str = "Infosys Springboard FastAPI Backend"
    PROJECT_DESCRIPTION: str = (
        "Production-ready FastAPI backend application configured with PostgreSQL, "
        "SQLAlchemy ORM, Pydantic validation, and interactive Swagger/OpenAPI documentation."
    )
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server settings
    HOST: str = "127.0.0.1"
    PORT: int = 8000

    # API Routing & Documentation
    API_V1_PREFIX: str = "/api/v1"
    DOCS_URL: str = "/docs"
    REDOC_URL: str = "/redoc"
    OPENAPI_URL: str = "/openapi.json"

    # PostgreSQL Database Credentials
    DB_DRIVER: str = "postgresql+psycopg2"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "root"
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "fastapi_db"

    # Direct database URL override (optional)
    DATABASE_URL: Optional[str] = None

    # CORS
    CORS_ORIGINS: List[str] = ["*"]

    @computed_field
    @property
    def async_database_url(self) -> str:
        """Construct async PostgreSQL connection string if needed."""
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @computed_field
    @property
    def sync_database_url(self) -> str:
        """Return explicit DATABASE_URL or construct from individual components."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"{self.DB_DRIVER}://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


settings = Settings()
