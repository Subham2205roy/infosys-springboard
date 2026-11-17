"""Pydantic schemas for Plans, Customers, Subscriptions, Invoices, Payments, and Audit Logs."""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict
from app.models.billing import BillingInterval, SubscriptionStatus, InvoiceStatus, PaymentStatus, LineItemType


# -------------------------------------------------------------
# Plan Schemas
# -------------------------------------------------------------
class PlanBase(BaseModel):
    name: str = Field(..., max_length=100, examples=["Pro Monthly"])
    code: str = Field(..., max_length=50, examples=["pro-monthly"])
    description: Optional[str] = Field(None, examples=["Professional plan for scaling teams"])
    price: float = Field(..., ge=0.0, examples=[29.99])
    billing_interval: BillingInterval = Field(default=BillingInterval.MONTHLY)
    trial_period_days: int = Field(default=14, ge=0)
    feature_entitlements: Dict[str, Any] = Field(default_factory=dict, examples=[{"seats": 5, "api_limit": 10000}])
    is_active: bool = True


class PlanCreate(PlanBase):
    pass


class PlanUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0.0)
    billing_interval: Optional[BillingInterval] = None
    trial_period_days: Optional[int] = Field(None, ge=0)
    feature_entitlements: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_archived: Optional[bool] = None


class PlanResponse(PlanBase):
    id: int
    is_archived: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------------------
# Customer Schemas
# -------------------------------------------------------------
class CustomerBase(BaseModel):
    email: str = Field(..., max_length=255, examples=["customer@example.com"])
    name: str = Field(..., max_length=200, examples=["Acme Corp"])
    company: Optional[str] = Field(None, max_length=200)
    currency: str = Field(default="USD", max_length=3)
    metadata_info: Dict[str, Any] = Field(default_factory=dict)


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    email: Optional[str] = Field(None, max_length=255)
    name: Optional[str] = Field(None, max_length=200)
    company: Optional[str] = Field(None, max_length=200)
    currency: Optional[str] = Field(None, max_length=3)
    metadata_info: Optional[Dict[str, Any]] = None


class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------------------
# Subscription Schemas
# -------------------------------------------------------------
class SubscriptionCreate(BaseModel):
    customer_id: int
    plan_id: int
    start_with_trial: bool = True
    custom_trial_days: Optional[int] = Field(None, ge=0)


class SubscriptionPlanChange(BaseModel):
    new_plan_id: int
    apply_proration: bool = True


class SubscriptionCancel(BaseModel):
    immediate: bool = False
    reason: Optional[str] = None
    refund_unused_period: bool = False


class SubscriptionResponse(BaseModel):
    id: int
    customer_id: int
    plan_id: int
    status: SubscriptionStatus
    trial_starts_at: Optional[datetime] = None
    trial_ends_at: Optional[datetime] = None
    activated_at: Optional[datetime] = None
    paused_at: Optional[datetime] = None
    resumed_at: Optional[datetime] = None
    past_due_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------------------
# Invoice & Billing Cycle Schemas
# -------------------------------------------------------------
class LineItemResponse(BaseModel):
    id: int
    invoice_id: int
    item_type: LineItemType
    description: str
    quantity: int
    unit_price: float
    amount: float
    metadata_info: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)


class BillingCycleResponse(BaseModel):
    id: int
    subscription_id: int
    cycle_start: datetime
    cycle_end: datetime
    is_invoiced: bool

    model_config = ConfigDict(from_attributes=True)


class InvoiceGenerateRequest(BaseModel):
    subscription_id: int
    tax_rate: float = Field(0.05, ge=0.0, le=1.0)
    due_days: int = Field(7, ge=1)


class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    customer_id: int
    subscription_id: Optional[int] = None
    billing_cycle_id: Optional[int] = None
    status: InvoiceStatus
    currency: str
    subtotal: float
    tax_rate: float = 0.0
    tax: float
    total_amount: float
    amount_paid: float = 0.0
    amount_refunded: float = 0.0
    due_date: datetime
    paid_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaymentResponse(BaseModel):
    id: int
    transaction_reference: str
    invoice_id: int
    customer_id: int
    amount: float
    currency: str
    payment_method: str
    status: PaymentStatus
    failure_reason: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AuditLogResponse(BaseModel):
    id: int
    entity_name: str
    entity_id: int
    action: str
    old_state: Optional[Dict[str, Any]] = None
    new_state: Optional[Dict[str, Any]] = None
    performed_by: Optional[str] = None
    metadata_info: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
