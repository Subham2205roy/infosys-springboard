"""Mock Payment Gateway simulation, Webhook receiver, and Invoice PDF download endpoints."""

from datetime import datetime, timezone
from typing import Optional
import random
import uuid
import httpx
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_optional_current_user
from app.models.user import User
from app.models.billing import Invoice, Customer, PaymentStatus, InvoiceStatus
from app.schemas.payments import (
    MockPaymentProcessRequest,
    MockPaymentProcessResponse,
    PaymentWebhookPayload,
    RefundRequest,
    DetailedInvoiceResponse,
)
from app.services.payment_service import (
    handle_incoming_payment_webhook,
    process_cancellation_refund,
)
from app.services.pdf_service import generate_invoice_pdf

router = APIRouter(prefix="/payments", tags=["Payments & Webhooks"])


@router.post("/process-mock", response_model=MockPaymentProcessResponse)
async def process_mock_payment(req: MockPaymentProcessRequest, db: Session = Depends(get_db)):
    """
    Simulates a payment gateway (e.g. Stripe/Adyen/Paddle):
    - Configurable success/failure rate or forced status.
    - Sends an asynchronous HTTP webhook event to the billing system.
    """
    invoice = db.query(Invoice).filter(Invoice.id == req.invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    txn_ref = f"txn_{uuid.uuid4().hex[:12]}"
    
    # Determine outcome
    if req.force_status:
        chosen_status = req.force_status.lower()
    else:
        roll = random.random()
        chosen_status = "succeeded" if roll < req.success_rate else "failed"

    event_map = {
        "succeeded": "payment.succeeded",
        "failed": "payment.failed",
        "refunded": "payment.refunded",
    }
    event_type = event_map.get(chosen_status, "payment.failed")

    webhook_payload = {
        "event_id": f"evt_{uuid.uuid4().hex[:12]}",
        "event_type": event_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": {
            "invoice_id": invoice.id,
            "customer_id": req.customer_id,
            "amount": req.amount,
            "currency": req.currency,
            "transaction_reference": txn_ref,
            "payment_method": req.payment_method,
            "failure_reason": "Insufficient funds or test card decline" if chosen_status == "failed" else None,
        },
    }

    webhook_delivered = False
    status_code = None

    if req.webhook_url:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                res = await client.post(req.webhook_url, json=webhook_payload)
                webhook_delivered = res.status_code == 200
                status_code = res.status_code
        except Exception as exc:
            webhook_delivered = False
            status_code = 500
    else:
        try:
            handle_incoming_payment_webhook(db, webhook_payload)
            webhook_delivered = True
            status_code = 200
        except Exception as e:
            webhook_delivered = False
            status_code = 500

    payment_status_enum = (
        PaymentStatus.SUCCEEDED if chosen_status == "succeeded" else PaymentStatus.FAILED
    )

    return MockPaymentProcessResponse(
        transaction_reference=txn_ref,
        invoice_id=invoice.id,
        status=payment_status_enum,
        amount=req.amount,
        currency=req.currency,
        webhook_delivered=webhook_delivered,
        webhook_response_code=status_code,
        message=f"Mock payment processed with outcome '{chosen_status}'. Webhook dispatched.",
    )


@router.post("/webhook", status_code=status.HTTP_200_OK)
def payment_webhook_endpoint(payload: PaymentWebhookPayload, db: Session = Depends(get_db)):
    """
    Receives incoming webhook events from payment gateway (payment.succeeded, payment.failed, payment.refunded).
    Updates invoice, subscription status, and dispatches notification alerts.
    """
    return handle_incoming_payment_webhook(db, payload.model_dump())


@router.post("/refund", status_code=status.HTTP_200_OK)
def refund_invoice_endpoint(refund_req: RefundRequest, db: Session = Depends(get_db)):
    """
    Process refund for cancellations or unused period adjustments,
    recording a refund line item against the relevant invoice.
    """
    return process_cancellation_refund(
        db,
        invoice_id=refund_req.invoice_id,
        refund_amount=refund_req.amount,
        reason=refund_req.reason,
    )


@router.get("/invoices/{invoice_id}/detailed", response_model=DetailedInvoiceResponse)
def get_detailed_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve full invoice details with itemized line items and user authorization check."""
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if current_user and current_user.role == "customer":
        cust = db.query(Customer).filter(Customer.id == inv.customer_id).first()
        if cust and cust.user_id != current_user.id and cust.email != current_user.email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return inv


@router.get("/invoices/{invoice_id}/pdf")
def download_invoice_pdf(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Generate and download styled PDF invoice with access authorization check."""
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if current_user and current_user.role == "customer":
        cust = db.query(Customer).filter(Customer.id == inv.customer_id).first()
        if cust and cust.user_id != current_user.id and cust.email != current_user.email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    pdf_bytes = generate_invoice_pdf(inv)
    filename = f"{inv.invoice_number}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
