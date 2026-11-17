"""Payment webhook event schemas and mock gateway payload definitions."""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict
from app.models.billing import PaymentStatus, InvoiceStatus, LineItemType


class LineItemResponse(BaseModel):
    id: int
    invoice_id: int
    item_type: LineItemType
    description: str
    quantity: int
    unit_price: float
    amount: float
    metadata_info: Dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class DetailedInvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    customer_id: int
    subscription_id: Optional[int] = None
    billing_cycle_id: Optional[int] = None
    status: InvoiceStatus
    currency: str
    subtotal: float
    tax_rate: float
    tax: float
    total_amount: float
    amount_paid: float
    amount_refunded: float
    due_date: datetime
    paid_at: Optional[datetime] = None
    created_at: datetime
    line_items: List[LineItemResponse] = []

    model_config = ConfigDict(from_attributes=True)


# -------------------------------------------------------------
# Mock Payment Gateway Request / Response
# -------------------------------------------------------------
class MockPaymentProcessRequest(BaseModel):
    invoice_id: int
    customer_id: int
    amount: float
    currency: str = "USD"
    payment_method: str = "credit_card"
    force_status: Optional[str] = Field(
        None,
        description="Optional override: 'succeeded', 'failed', 'refunded'. If None, uses simulated success rate.",
    )
    success_rate: float = Field(0.90, ge=0.0, le=1.0, description="Probability (0.0 to 1.0) of payment success")
    webhook_url: Optional[str] = Field(
        None,
        description="URL to POST webhook to. If omitted, uses local app /api/v1/payments/webhook endpoint",
    )


class MockPaymentProcessResponse(BaseModel):
    transaction_reference: str
    invoice_id: int
    status: PaymentStatus
    amount: float
    currency: str
    webhook_delivered: bool
    webhook_response_code: Optional[int] = None
    message: str


# -------------------------------------------------------------
# Webhook Payload
# -------------------------------------------------------------
class PaymentWebhookPayload(BaseModel):
    event_id: str
    event_type: str = Field(..., examples=["payment.succeeded", "payment.failed", "payment.refunded"])
    timestamp: datetime
    data: Dict[str, Any] = Field(
        ...,
        description="Payload containing invoice_id, customer_id, amount, currency, transaction_reference",
    )


class RefundRequest(BaseModel):
    invoice_id: int
    amount: Optional[float] = Field(None, description="Amount to refund. If omitted, refunds full paid amount or unused portion.")
    reason: Optional[str] = Field("Customer cancellation refund", description="Reason for refund")
