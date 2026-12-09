"""Unit tests for Milestone 3 Task 3: Audit Log Viewer, Customer Billing History, Subscription Change History & Activity Summary."""

import uuid
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.billing import (
    Customer,
    Plan,
    Subscription,
    SubscriptionStatus,
    InvoiceStatus,
    LineItemType,
)
from app.services.invoice_engine import create_invoice

client = TestClient(app)


def test_audit_log_viewer_filters(db_session: Session):
    """Verify GET /api/v1/audit-logs supports customer_id, entity_type, action, and date range filters."""
    uid = uuid.uuid4().hex[:8]
    cust = Customer(email=f"m3_audit_{uid}@example.com", name="Audit Corp")
    plan1 = Plan(name=f"M3 Basic {uid}", code=f"m3-basic-{uid}", price=500.00, trial_period_days=0)
    plan2 = Plan(name=f"M3 Pro {uid}", code=f"m3-pro-{uid}", price=1000.00, trial_period_days=0)
    db_session.add_all([cust, plan1, plan2])
    db_session.commit()

    # Subscribe and change plan to generate subscription audit logs
    sub_res = client.post(
        "/api/v1/subscriptions",
        json={"customer_id": cust.id, "plan_id": plan1.id, "start_with_trial": False},
    )
    assert sub_res.status_code == 201
    sub_id = sub_res.json()["id"]

    chg_res = client.post(
        f"/api/v1/subscriptions/{sub_id}/change-plan",
        json={"new_plan_id": plan2.id},
    )
    assert chg_res.status_code == 200

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    res = client.get(
        f"/api/v1/audit-logs?customer_id={cust.id}&entity_type=subscriptions&action=plan_changed&start_date={today}&end_date={today}"
    )
    assert res.status_code == 200
    logs = res.json()
    assert len(logs) >= 1
    assert all(l["action"] == "plan_changed" and l["entity_name"] == "subscriptions" for l in logs)


def test_customer_billing_history_and_subscription_history(db_session: Session):
    """Verify GET /customers/{id}/billing-history and GET /subscriptions/{id}/history (Basic -> Pro -> Enterprise)."""
    uid = uuid.uuid4().hex[:8]
    cust = Customer(email=f"m3_hist_{uid}@example.com", name="Timeline Tester", company="ABC Company")
    basic = Plan(name=f"Basic {uid}", code=f"basic-{uid}", price=499.00, trial_period_days=0)
    pro = Plan(name=f"Pro {uid}", code=f"pro-{uid}", price=1000.00, trial_period_days=0)
    ent = Plan(name=f"Enterprise {uid}", code=f"ent-{uid}", price=2000.00, trial_period_days=0)
    db_session.add_all([cust, basic, pro, ent])
    db_session.commit()

    # 1. Subscribe to Basic (active)
    sub_res = client.post(
        "/api/v1/subscriptions",
        json={"customer_id": cust.id, "plan_id": basic.id, "start_with_trial": False},
    )
    assert sub_res.status_code == 201
    sub_id = sub_res.json()["id"]

    # 2. Upgrade Basic -> Pro, then Pro -> Enterprise
    assert client.post(f"/api/v1/subscriptions/{sub_id}/change-plan", json={"new_plan_id": pro.id}).status_code == 200
    assert client.post(f"/api/v1/subscriptions/{sub_id}/change-plan", json={"new_plan_id": ent.id}).status_code == 200

    # 3. Check Subscription Change History API
    sub_hist_res = client.get(f"/api/v1/subscriptions/{sub_id}/history")
    assert sub_hist_res.status_code == 200
    sub_hist = sub_hist_res.json()
    assert sub_hist["current_plan"]["name"] == ent.name
    assert len(sub_hist["plan_changes"]) == 2
    assert sub_hist["plan_changes"][0]["transition"] == f"{basic.name} → {pro.name}"
    assert sub_hist["plan_changes"][1]["transition"] == f"{pro.name} → {ent.name}"

    # 4. Pay one invoice so payment_received appears in timeline
    invs_res = client.get(f"/api/v1/invoices?customer_id={cust.id}")
    assert invs_res.status_code == 200
    first_inv = invs_res.json()[0]
    pay_res = client.post(
        "/api/v1/payments/process-mock",
        json={
            "invoice_id": first_inv["id"],
            "customer_id": cust.id,
            "amount": float(first_inv["total_amount"]),
            "force_status": "succeeded",
        },
    )
    assert pay_res.status_code == 200

    # 5. Check Customer Billing Timeline API
    tl_res = client.get(f"/api/v1/customers/{cust.id}/billing-history")
    assert tl_res.status_code == 200
    tl = tl_res.json()
    assert tl["customer_name"] == "Timeline Tester"
    event_types = [e["event_type"] for e in tl["timeline"]]
    assert "customer_created" in event_types
    assert "subscription_created" in event_types
    assert "plan_changed" in event_types
    assert "invoice_generated" in event_types
    assert "payment_received" in event_types


def test_customer_activity_summary_and_isolation(db_session: Session):
    """Verify GET /customers/{id}/activity-summary counts and cross-user 403 isolation."""
    uid = uuid.uuid4().hex[:8]

    # Create User A & User B
    u_a = client.post(
        "/api/v1/auth/signup",
        json={"email": f"m3_a_{uid}@example.com", "password": "Password123!", "full_name": "User A", "role": "customer"},
    )
    u_b = client.post(
        "/api/v1/auth/signup",
        json={"email": f"m3_b_{uid}@example.com", "password": "Password123!", "full_name": "User B", "role": "customer"},
    )
    assert u_a.status_code == 201 and u_b.status_code == 201
    token_a = u_a.json()["access_token"]
    token_b = u_b.json()["access_token"]

    cust_a = db_session.query(Customer).filter(Customer.email == f"m3_a_{uid}@example.com").first()
    plan = Plan(name=f"M3 Sum Plan {uid}", code=f"m3-sum-{uid}", price=200.00, trial_period_days=0)
    db_session.add(plan)
    db_session.commit()

    now = datetime.now(timezone.utc)
    sub_a = Subscription(
        customer_id=cust_a.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        current_period_start=now,
        current_period_end=now + timedelta(days=30),
    )
    db_session.add(sub_a)
    db_session.flush()

    items = [{"item_type": LineItemType.PLAN_FEE, "description": "M3 Sum Plan", "quantity": 1, "unit_price": 200.0, "amount": 200.0}]
    inv1 = create_invoice(db=db_session, customer_id=cust_a.id, subscription_id=sub_a.id, line_items_data=items, tax_rate=0.0, status=InvoiceStatus.OPEN)
    inv2 = create_invoice(db=db_session, customer_id=cust_a.id, subscription_id=sub_a.id, line_items_data=items, tax_rate=0.0, status=InvoiceStatus.OPEN)
    db_session.commit()

    # Pay inv1 (success), fail inv2 (failed), refund inv1
    client.post(
        "/api/v1/payments/process-mock",
        json={"invoice_id": inv1.id, "customer_id": cust_a.id, "amount": float(inv1.total_amount), "force_status": "succeeded"},
    )
    client.post(
        "/api/v1/payments/process-mock",
        json={"invoice_id": inv2.id, "customer_id": cust_a.id, "amount": float(inv2.total_amount), "force_status": "failed"},
    )
    refund_res = client.post(
        "/api/v1/payments/refund",
        json={"invoice_id": inv1.id, "amount": 50.0, "reason": "Partial refund"},
    )
    assert refund_res.status_code == 200

    # User A can access own activity summary
    sum_res = client.get(
        f"/api/v1/customers/{cust_a.id}/activity-summary",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert sum_res.status_code == 200
    summary = sum_res.json()
    assert summary["total_invoices"] == 2
    assert summary["total_paid"] == 1
    assert summary["failed_payments"] == 1
    assert summary["refunds"] == 1
    assert summary["active_subscriptions"] == 0  # inv2 failure transitioned sub_a to past_due

    # User B is blocked (403 Forbidden) from User A's billing history, summary, and subscription history
    assert client.get(f"/api/v1/customers/{cust_a.id}/activity-summary", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403
    assert client.get(f"/api/v1/customers/{cust_a.id}/billing-history", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403
    assert client.get(f"/api/v1/subscriptions/{sub_a.id}/history", headers={"Authorization": f"Bearer {token_b}"}).status_code == 403
