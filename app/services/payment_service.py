"""Payment processing, webhook handling, and refund services."""

from datetime import datetime, timezone
import uuid
import logging
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.billing import (
    Customer,
    Subscription,
    SubscriptionStatus,
    Invoice,
    InvoiceStatus,
    InvoiceLineItem,
    LineItemType,
    Payment,
    PaymentStatus,
    AuditLog,
)
from app.services.subscription_state_machine import transition_subscription_state
from app.services.invoice_engine import generate_unique_invoice_number

logger = logging.getLogger(__name__)


def send_payment_notification(event_type: str, invoice: Invoice, customer: Customer, payment_data: Dict[str, Any]):
    """
    Simulate customer notifications (payment confirmation / payment failure alert).
    In production, triggers email or Slack notification dispatchers.
    """
    if event_type == "payment.succeeded":
        logger.info(
            f"🔔 [NOTIFICATION - SUCCESS]: Receipt sent to {customer.email} for Invoice {invoice.invoice_number}. Amount: {invoice.currency} {payment_data.get('amount')}"
        )
    elif event_type == "payment.failed":
        logger.warning(
            f"⚠️ [NOTIFICATION - ALERT]: Payment failed notification sent to {customer.email} for Invoice {invoice.invoice_number}. Reason: {payment_data.get('failure_reason', 'Declined')}"
        )
    elif event_type == "payment.refunded":
        logger.info(
            f"🔔 [NOTIFICATION - REFUND]: Refund confirmation sent to {customer.email} for Invoice {invoice.invoice_number}. Refunded: {invoice.currency} {payment_data.get('amount')}"
        )


def handle_incoming_payment_webhook(db: Session, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process incoming payment events (payment.succeeded, payment.failed, payment.refunded).
    Updates invoice and subscription status, records payments, and triggers notifications.
    """
    event_type = payload.get("event_type")
    data = payload.get("data", {})
    invoice_id = data.get("invoice_id")
    customer_id = data.get("customer_id")
    amount = float(data.get("amount", 0.0))
    currency = data.get("currency", "USD")
    transaction_ref = data.get("transaction_reference") or f"TXN-{uuid.uuid4().hex[:8].upper()}"
    failure_reason = data.get("failure_reason")

    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found")

    customer = db.query(Customer).filter(Customer.id == invoice.customer_id).first()

    now = datetime.now(timezone.utc)

    if event_type == "payment.succeeded":
        # 1. Record payment
        payment = Payment(
            transaction_reference=transaction_ref,
            invoice_id=invoice.id,
            customer_id=invoice.customer_id,
            amount=amount,
            currency=currency,
            payment_method=data.get("payment_method", "credit_card"),
            status=PaymentStatus.SUCCEEDED,
        )
        db.add(payment)

        # 2. Update Invoice
        invoice.amount_paid = float(invoice.amount_paid) + amount
        invoice.paid_at = now
        if invoice.amount_paid >= float(invoice.total_amount):
            invoice.status = InvoiceStatus.PAID
        
        # 3. Update subscription status if previously past_due or pending
        if invoice.subscription_id:
            sub = db.query(Subscription).filter(Subscription.id == invoice.subscription_id).first()
            if sub and sub.status in (SubscriptionStatus.PAST_DUE, SubscriptionStatus.TRIAL):
                transition_subscription_state(
                    db,
                    sub,
                    SubscriptionStatus.ACTIVE,
                    performed_by="payment_webhook",
                    reason="Payment received successfully",
                )

        # 4. Audit Log
        audit = AuditLog(
            entity_name="payments",
            entity_id=invoice.id,
            action="payment_succeeded",
            old_state={"status": invoice.status.value},
            new_state={"payment_status": PaymentStatus.SUCCEEDED.value, "amount_paid": invoice.amount_paid},
            performed_by="payment_webhook",
            metadata_info={"transaction_ref": transaction_ref},
        )
        db.add(audit)
        db.commit()

        # 5. Dispatch notification
        send_payment_notification(event_type, invoice, customer, data)
        return {"status": "success", "invoice_status": invoice.status.value, "amount_paid": invoice.amount_paid}

    elif event_type == "payment.failed":
        # 1. Record failed payment
        payment = Payment(
            transaction_reference=transaction_ref,
            invoice_id=invoice.id,
            customer_id=invoice.customer_id,
            amount=amount,
            currency=currency,
            payment_method=data.get("payment_method", "credit_card"),
            status=PaymentStatus.FAILED,
            failure_reason=failure_reason or "Card declined or insufficient funds",
        )
        db.add(payment)

        # 2. If subscription active, transition to past_due
        if invoice.subscription_id:
            sub = db.query(Subscription).filter(Subscription.id == invoice.subscription_id).first()
            if sub and sub.status == SubscriptionStatus.ACTIVE:
                transition_subscription_state(
                    db,
                    sub,
                    SubscriptionStatus.PAST_DUE,
                    performed_by="payment_webhook",
                    reason=f"Payment failed: {failure_reason}",
                )

        # 3. Audit Log
        audit = AuditLog(
            entity_name="payments",
            entity_id=invoice.id,
            action="payment_failed",
            old_state={"status": invoice.status.value},
            new_state={"payment_status": PaymentStatus.FAILED.value, "failure_reason": failure_reason},
            performed_by="payment_webhook",
            metadata_info={"transaction_ref": transaction_ref},
        )
        db.add(audit)
        db.commit()

        # 4. Dispatch failure alert
        send_payment_notification(event_type, invoice, customer, data)
        return {"status": "failed_recorded", "invoice_status": invoice.status.value}

    elif event_type == "payment.refunded":
        # 1. Record refund payment entry
        payment = Payment(
            transaction_reference=f"REF-{transaction_ref}",
            invoice_id=invoice.id,
            customer_id=invoice.customer_id,
            amount=-abs(amount),
            currency=currency,
            payment_method="refund",
            status=PaymentStatus.REFUNDED,
        )
        db.add(payment)

        # 2. Add refund line item to invoice
        refund_line = InvoiceLineItem(
            invoice_id=invoice.id,
            item_type=LineItemType.REFUND,
            description=f"Refund: {data.get('reason', 'Cancellation refund')}",
            quantity=1,
            unit_price=-abs(amount),
            amount=-abs(amount),
            metadata_info={"transaction_ref": transaction_ref},
        )
        db.add(refund_line)

        # 3. Update invoice amount_refunded
        invoice.amount_refunded = float(invoice.amount_refunded) + abs(amount)

        # 4. Audit Log
        audit = AuditLog(
            entity_name="invoices",
            entity_id=invoice.id,
            action="invoice_refunded",
            old_state={"amount_refunded": float(invoice.amount_refunded) - abs(amount)},
            new_state={"amount_refunded": invoice.amount_refunded},
            performed_by="payment_webhook",
            metadata_info={"refund_amount": amount},
        )
        db.add(audit)
        db.commit()

        # 5. Dispatch refund notification
        send_payment_notification(event_type, invoice, customer, data)
        return {"status": "refund_recorded", "amount_refunded": invoice.amount_refunded}

    else:
        raise HTTPException(status_code=400, detail=f"Unsupported event type: {event_type}")


def process_cancellation_refund(
    db: Session,
    invoice_id: int,
    refund_amount: Optional[float] = None,
    reason: Optional[str] = "Cancellation refund",
) -> Dict[str, Any]:
    """
    Process a refund for an invoice upon cancellation with unused period calculations,
    records refund line item against the invoice, and updates invoice and payment records.
    """
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    if invoice.status != InvoiceStatus.PAID and float(invoice.amount_paid) <= 0:
        raise HTTPException(status_code=400, detail="Cannot refund an unpaid invoice")

    max_refundable = float(invoice.amount_paid) - float(invoice.amount_refunded)
    if max_refundable <= 0:
        raise HTTPException(status_code=400, detail="Invoice is already fully refunded")

    actual_refund = min(refund_amount, max_refundable) if refund_amount is not None else max_refundable
    actual_refund = round(actual_refund, 2)

    # Use webhook handler logic for uniform processing
    payload = {
        "event_id": f"evt_{uuid.uuid4().hex[:12]}",
        "event_type": "payment.refunded",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "data": {
            "invoice_id": invoice.id,
            "customer_id": invoice.customer_id,
            "amount": actual_refund,
            "currency": invoice.currency,
            "transaction_reference": f"REF-{uuid.uuid4().hex[:8].upper()}",
            "reason": reason,
        },
    }
    return handle_incoming_payment_webhook(db, payload)
