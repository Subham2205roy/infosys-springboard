"""Schemas for Item CRUD operations."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    title: str = Field(..., max_length=255, description="Title of the item", examples=["Setup PostgreSQL"])
    description: Optional[str] = Field(None, description="Detailed description of the item", examples=["Configure SQLAlchemy connection and test queries"])
    is_active: bool = Field(True, description="Whether the item is active", examples=[True])


class ItemCreate(ItemBase):
    """Schema for creating a new Item."""
    pass


class ItemUpdate(BaseModel):
    """Schema for updating an existing Item."""
    title: Optional[str] = Field(None, max_length=255, description="Title of the item")
    description: Optional[str] = Field(None, description="Detailed description")
    is_active: Optional[bool] = Field(None, description="Active status")


class ItemResponse(ItemBase):
    """Schema for Item response serialization."""
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Unique integer ID")
    created_at: datetime = Field(..., description="Timestamp when created")
    updated_at: datetime = Field(..., description="Timestamp when last updated")
