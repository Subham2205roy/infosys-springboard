"""Invoice generation engine with itemized line items, tax calculation, and unique numbering."""

from datetime import datetime, timezone, timedelta
import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.billing import (
    Customer,
    Subscription,
    BillingCycle,
    Invoice,
    InvoiceLineItem,
    InvoiceStatus,
    LineItemType,
    AuditLog,
)


def generate_unique_invoice_number() -> str:
    """Generate a globally unique standardized invoice number, e.g. INV-202611-9F3B1A."""
    date_str = datetime.now(timezone.utc).strftime("%Y%m")
    unique_suffix = uuid.uuid4().hex[:6].upper()
    return f"INV-{date_str}-{unique_suffix}"


def create_invoice(
    db: Session,
    customer_id: int,
    subscription_id: Optional[int] = None,
    billing_cycle_id: Optional[int] = None,
    line_items_data: Optional[List[Dict[str, Any]]] = None,
    tax_rate: float = 0.05,  # 5% default configurable tax
    currency: str = "USD",
    due_days: int = 7,
    status: InvoiceStatus = InvoiceStatus.OPEN,
) -> Invoice:
    """
    Builds and stores an invoice record with line items, tax calculation, and unique invoice number.
    """
    if line_items_data is None:
        line_items_data = []

    subtotal = sum(item.get("amount", 0.0) for item in line_items_data)
    # Tax applied only on non-negative portions or standard subtotal
    taxable_subtotal = max(0.0, subtotal)
    tax = round(taxable_subtotal * tax_rate, 2)
    total_amount = max(0.0, round(subtotal + tax, 2))

    now = datetime.now(timezone.utc)
    due_date = now + timedelta(days=due_days)

    invoice = Invoice(
        invoice_number=generate_unique_invoice_number(),
        customer_id=customer_id,
        subscription_id=subscription_id,
        billing_cycle_id=billing_cycle_id,
        status=status,
        currency=currency,
        subtotal=round(subtotal, 2),
        tax_rate=round(tax_rate, 4),
        tax=tax,
        total_amount=total_amount,
        amount_paid=0.0,
        amount_refunded=0.0,
        due_date=due_date,
    )
    db.add(invoice)
    db.flush()

    # Add Line items
    for item in line_items_data:
        line_item = InvoiceLineItem(
            invoice_id=invoice.id,
            item_type=item.get("item_type", LineItemType.PLAN_FEE),
            description=item.get("description", "Charge"),
            quantity=item.get("quantity", 1),
            unit_price=round(item.get("unit_price", 0.0), 2),
            amount=round(item.get("amount", 0.0), 2),
            metadata_info=item.get("metadata_info", {}),
        )
        db.add(line_item)

    audit = AuditLog(
        entity_name="invoices",
        entity_id=invoice.id,
        action="invoice_created",
        old_state=None,
        new_state={
            "invoice_number": invoice.invoice_number,
            "subtotal": invoice.subtotal,
            "tax": invoice.tax,
            "total_amount": invoice.total_amount,
            "line_items_count": len(line_items_data),
        },
        performed_by="invoice_engine",
        metadata_info={"subscription_id": subscription_id, "billing_cycle_id": billing_cycle_id},
    )
    db.add(audit)
    db.flush()
    return invoice
