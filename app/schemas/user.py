"""Pydantic schemas for User authentication."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    email: str = Field(..., max_length=255, examples=["user@example.com"])
    full_name: str = Field(..., max_length=200, examples=["John Doe"])


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, examples=["secret123"])
    role: Optional[str] = Field(default="customer", max_length=50, examples=["customer", "admin", "billing_manager"])


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    role: str = "customer"
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
