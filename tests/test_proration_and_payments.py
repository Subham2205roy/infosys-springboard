"""Tests for Weeks 3-4: Invoice generation engine, proration, mock payment gateway, webhooks, and refunds."""

from datetime import datetime, timezone, timedelta
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.billing import (
    Customer,
    Plan,
    Subscription,
    SubscriptionStatus,
    Invoice,
    InvoiceStatus,
    InvoiceLineItem,
    LineItemType,
    Payment,
    PaymentStatus,
)
from app.services.proration_service import calculate_upgrade_proration, calculate_unused_period_refund
from app.services.invoice_engine import create_invoice
from app.services.payment_service import process_cancellation_refund

client = TestClient(app)


def test_proration_calculation():
    """Verify unused credit calculation and new plan charges for mid-cycle upgrades."""
    start = datetime(2026, 11, 1, 0, 0, 0, tzinfo=timezone.utc)
    end = datetime(2026, 12, 1, 0, 0, 0, tzinfo=timezone.utc)
    midpoint = datetime(2026, 11, 16, 0, 0, 0, tzinfo=timezone.utc)  # Exactly half cycle

    current_price = 30.00
    new_price = 60.00

    proration = calculate_upgrade_proration(
        current_plan_price=current_price,
        new_plan_price=new_price,
        period_start=start,
        period_end=end,
        effective_date=midpoint,
    )

    # Approximately half of 30 is 15 credit, half of 60 is 30 charge, net is 15
    assert proration.unused_credit > 14.0 and proration.unused_credit < 16.0
    assert proration.new_plan_charge > 29.0 and proration.new_plan_charge < 31.0
    assert proration.net_amount > 14.0 and proration.net_amount < 16.0


def test_invoice_generation_engine(db_session: Session):
    """Test invoice generation with line items (plan fee, usage charge, proration credit), tax, and unique numbering."""
    uid = uuid.uuid4().hex[:8]
    customer = Customer(email=f"inv_engine_{uid}@example.com", name="Invoice Engine Tester")
    db_session.add(customer)
    db_session.commit()

    line_items = [
        {"item_type": LineItemType.PLAN_FEE, "description": "Base Plan Fee", "unit_price": 100.0, "amount": 100.0},
        {"item_type": LineItemType.USAGE_CHARGE, "description": "Extra API Calls", "unit_price": 25.0, "amount": 25.0},
        {"item_type": LineItemType.PRORATION_CREDIT, "description": "Proration Credit", "unit_price": -20.0, "amount": -20.0},
    ]

    inv = create_invoice(
        db=db_session,
        customer_id=customer.id,
        line_items_data=line_items,
        tax_rate=0.10,  # 10% tax
    )
    db_session.commit()

    assert inv.invoice_number.startswith("INV-")
    # Subtotal = 100 + 25 - 20 = 105.00
    assert float(inv.subtotal) == 105.00
    # Tax = 10.50
    assert float(inv.tax) == 10.50
    # Total = 115.50
    assert float(inv.total_amount) == 115.50

    # Retrieve via API with detailed line items
    res = client.get(f"/api/v1/payments/invoices/{inv.id}/detailed")
    assert res.status_code == 200
    data = res.json()
    assert len(data["line_items"]) == 3
    assert data["total_amount"] == 115.50


def test_mock_payment_gateway_success(db_session: Session):
    """Test mock payment gateway simulating success and processing webhook event."""
    uid = uuid.uuid4().hex[:8]
    customer = Customer(email=f"payer_success_{uid}@example.com", name="Successful Payer")
    db_session.add(customer)
    db_session.commit()

    inv = create_invoice(
        db=db_session,
        customer_id=customer.id,
        line_items_data=[{"item_type": LineItemType.PLAN_FEE, "description": "Plan", "amount": 50.0}],
    )
    db_session.commit()

    res = client.post(
        "/api/v1/payments/process-mock",
        json={
            "invoice_id": inv.id,
            "customer_id": customer.id,
            "amount": float(inv.total_amount),
            "force_status": "succeeded",
        },
    )
    assert res.status_code == 200
    resp_data = res.json()
    assert resp_data["status"] == "succeeded"
    assert resp_data["webhook_delivered"] is True

    # Check that invoice is updated to paid
    db_session.refresh(inv)
    assert inv.status == InvoiceStatus.PAID
    assert float(inv.amount_paid) == float(inv.total_amount)
    assert inv.paid_at is not None


def test_mock_payment_gateway_failure_transitions_to_past_due(db_session: Session):
    """Test that failed payment sets invoice unpaid and transitions active subscription to past_due."""
    uid = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"payer_fail_{uid}@example.com", name="Failing Payer")
    plan = Plan(name=f"Fail Plan {uid}", code=f"fail-plan-{uid}", price=40.0)
    db_session.add_all([customer, plan])
    db_session.commit()

    sub = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        current_period_start=now,
        current_period_end=now + timedelta(days=30),
    )
    db_session.add(sub)
    db_session.commit()

    inv = create_invoice(
        db=db_session,
        customer_id=customer.id,
        subscription_id=sub.id,
        line_items_data=[{"item_type": LineItemType.PLAN_FEE, "description": "Plan", "amount": 40.0}],
    )
    db_session.commit()

    res = client.post(
        "/api/v1/payments/process-mock",
        json={
            "invoice_id": inv.id,
            "customer_id": customer.id,
            "amount": float(inv.total_amount),
            "force_status": "failed",
        },
    )
    assert res.status_code == 200
    resp_data = res.json()
    assert resp_data["status"] == "failed"

    db_session.refresh(sub)
    assert sub.status == SubscriptionStatus.PAST_DUE
    assert sub.past_due_at is not None


def test_cancellation_with_unused_period_refund(db_session: Session):
    """Test cancellation of subscription with automatic unused period calculation and refund line item recording."""
    uid = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"refund_tester_{uid}@example.com", name="Refund Tester")
    plan = Plan(name=f"Refund Plan {uid}", code=f"ref-plan-{uid}", price=100.0)
    db_session.add_all([customer, plan])
    db_session.commit()

    # Subscription with 30-day period, starting today
    sub = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        current_period_start=now,
        current_period_end=now + timedelta(days=30),
    )
    db_session.add(sub)
    db_session.commit()

    # Paid invoice
    inv = create_invoice(
        db=db_session,
        customer_id=customer.id,
        subscription_id=sub.id,
        line_items_data=[{"item_type": LineItemType.PLAN_FEE, "description": "100 Plan Fee", "amount": 100.0}],
        tax_rate=0.0,
    )
    inv.status = InvoiceStatus.PAID
    inv.amount_paid = 100.0
    inv.paid_at = now
    db_session.commit()

    # Cancel subscription immediately with refund requested
    res = client.post(
        f"/api/v1/subscriptions/{sub.id}/cancel",
        json={
            "immediate": True,
            "reason": "Unhappy customer",
            "refund_unused_period": True,
        },
    )
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"

    # Verify refund line item recorded against invoice
    db_session.refresh(inv)
    assert float(inv.amount_refunded) > 90.0  # almost full refund since cancelled immediately
    refund_line = (
        db_session.query(InvoiceLineItem)
        .filter(InvoiceLineItem.invoice_id == inv.id, InvoiceLineItem.item_type == LineItemType.REFUND)
        .first()
    )
    assert refund_line is not None
    assert float(refund_line.amount) < 0
