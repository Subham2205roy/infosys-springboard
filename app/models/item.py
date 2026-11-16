"""Sample SQLAlchemy ORM model demonstrating table definition and schema mapping."""

from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text, Boolean
from app.models.base import Base, TimestampMixin


class Item(Base, TimestampMixin):
    """Item ORM model representing project items stored in PostgreSQL."""

    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Item(id={self.id}, title='{self.title}', active={self.is_active})>"
