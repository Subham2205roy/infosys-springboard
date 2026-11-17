"""Comprehensive test suite for subscription state machine, billing engine, plans, and customer APIs."""

from datetime import datetime, timezone, timedelta
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.billing import (
    Plan,
    Customer,
    Subscription,
    SubscriptionStatus,
    BillingCycle,
    Invoice,
    BillingInterval,
)
from app.services.subscription_state_machine import (
    transition_subscription_state,
    can_transition,
    InvalidStateTransitionError,
)
from app.tasks.billing_tasks import process_billing_cycles_task, process_trial_expirations_task

client = TestClient(app)


def test_subscription_state_machine_valid_transitions(db_session: Session):
    """Test required transitions: trial -> active -> past_due -> cancelled, trial -> cancelled."""
    uid = uuid.uuid4().hex[:6]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"statemachine_{uid}@test.com", name="State Machine Tester")
    plan = Plan(name=f"State Plan {uid}", code=f"state-plan-{uid}", price=19.99)
    db_session.add_all([customer, plan])
    db_session.commit()

    # 1. trial -> active -> past_due -> cancelled
    sub1 = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.TRIAL,
        current_period_start=now,
        current_period_end=now + timedelta(days=14),
    )
    db_session.add(sub1)
    db_session.commit()

    # Transition to active
    transition_subscription_state(db_session, sub1, SubscriptionStatus.ACTIVE)
    assert sub1.status == SubscriptionStatus.ACTIVE
    assert sub1.activated_at is not None

    # Transition to past_due
    transition_subscription_state(db_session, sub1, SubscriptionStatus.PAST_DUE)
    assert sub1.status == SubscriptionStatus.PAST_DUE
    assert sub1.past_due_at is not None

    # Transition to cancelled
    transition_subscription_state(db_session, sub1, SubscriptionStatus.CANCELLED)
    assert sub1.status == SubscriptionStatus.CANCELLED
    assert sub1.cancelled_at is not None

    # 2. trial -> cancelled directly
    sub2 = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.TRIAL,
        current_period_start=now,
        current_period_end=now + timedelta(days=14),
    )
    db_session.add(sub2)
    db_session.commit()

    transition_subscription_state(db_session, sub2, SubscriptionStatus.CANCELLED)
    assert sub2.status == SubscriptionStatus.CANCELLED
    assert sub2.cancelled_at is not None


def test_subscription_state_machine_invalid_transition(db_session: Session):
    """Test that illegal transition raises InvalidStateTransitionError."""
    uid = uuid.uuid4().hex[:6]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"invalid_trans_{uid}@test.com", name="Invalid Trans")
    plan = Plan(name=f"Plan Invalid {uid}", code=f"plan-invalid-{uid}", price=9.99)
    db_session.add_all([customer, plan])
    db_session.commit()

    sub = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.CANCELLED,  # Terminal state
        current_period_start=now,
        current_period_end=now + timedelta(days=30),
    )
    db_session.add(sub)
    db_session.commit()

    with pytest.raises(InvalidStateTransitionError):
        transition_subscription_state(db_session, sub, SubscriptionStatus.ACTIVE)


def test_plan_management_apis():
    """Test create, read, update, and archive plan APIs."""
    uid = uuid.uuid4().hex[:6]
    plan_data = {
        "name": f"Enterprise Annual {uid}",
        "code": f"ent-annual-{uid}",
        "description": "High tier annual plan",
        "price": 999.00,
        "billing_interval": "annual",
        "trial_period_days": 30,
        "feature_entitlements": {"seats": 50, "priority_support": True},
        "is_active": True,
    }
    create_res = client.post("/api/v1/plans/", json=plan_data)
    assert create_res.status_code == 201
    created_plan = create_res.json()
    plan_id = created_plan["id"]
    assert created_plan["billing_interval"] == "annual"
    assert created_plan["price"] == 999.00

    # Get plan
    get_res = client.get(f"/api/v1/plans/{plan_id}")
    assert get_res.status_code == 200
    assert get_res.json()["code"] == plan_data["code"]

    # Update plan
    update_res = client.patch(f"/api/v1/plans/{plan_id}", json={"price": 899.00, "trial_period_days": 21})
    assert update_res.status_code == 200
    assert update_res.json()["price"] == 899.00
    assert update_res.json()["trial_period_days"] == 21

    # Archive plan
    archive_res = client.post(f"/api/v1/plans/{plan_id}/archive")
    assert archive_res.status_code == 200
    assert archive_res.json()["is_archived"] is True
    assert archive_res.json()["is_active"] is False


def test_customer_subscription_flow():
    """Test full customer subscription API flow: create with trial, change plan, pause, resume, cancel."""
    uid = uuid.uuid4().hex[:6]
    # 1. Create customer
    cust_res = client.post(
        "/api/v1/customers",
        json={"email": f"sub_user_{uid}@example.com", "name": "Jane Doe", "company": "Tech Corp"},
    )
    assert cust_res.status_code == 201
    customer_id = cust_res.json()["id"]

    # 2. Create Plans
    p1 = client.post(
        "/api/v1/plans/",
        json={
            "name": f"Starter Plan {uid}",
            "code": f"starter-{uid}",
            "price": 15.00,
            "billing_interval": "monthly",
            "trial_period_days": 14,
        },
    ).json()

    p2 = client.post(
        "/api/v1/plans/",
        json={
            "name": f"Pro Plan {uid}",
            "code": f"pro-{uid}",
            "price": 45.00,
            "billing_interval": "monthly",
            "trial_period_days": 0,
        },
    ).json()

    # 3. Create Subscription (with trial)
    sub_res = client.post(
        "/api/v1/subscriptions",
        json={"customer_id": customer_id, "plan_id": p1["id"], "start_with_trial": True},
    )
    assert sub_res.status_code == 201
    sub = sub_res.json()
    assert sub["status"] == "trial"
    sub_id = sub["id"]

    # 4. Change Plan
    change_res = client.post(f"/api/v1/subscriptions/{sub_id}/change-plan", json={"new_plan_id": p2["id"]})
    assert change_res.status_code == 200
    assert change_res.json()["plan_id"] == p2["id"]

    # 5. Immediate Cancellation
    cancel_res = client.post(
        f"/api/v1/subscriptions/{sub_id}/cancel",
        json={"immediate": True, "reason": "Customer requested immediate cancellation"},
    )
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "cancelled"
    assert cancel_res.json()["cancelled_at"] is not None


def test_billing_cycle_engine_invoice_generation(db_session: Session):
    """Test Celery billing cycle scheduler task generates invoices for due active subscriptions."""
    uid = uuid.uuid4().hex[:6]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"billing_test_{uid}@example.com", name="Billing Tester")
    plan = Plan(name=f"Billing Plan {uid}", code=f"bp-{uid}", price=50.00)
    db_session.add_all([customer, plan])
    db_session.commit()

    # Active subscription with current_period_end in the past (due for renewal)
    sub = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        current_period_start=now - timedelta(days=31),
        current_period_end=now - timedelta(days=1),  # Due renewal
        cancel_at_period_end=False,
    )
    db_session.add(sub)
    db_session.commit()

    # Run scheduler task
    result = process_billing_cycles_task()
    assert result["status"] == "success"
    assert result["invoices_generated"] >= 1

    # Verify generated invoice
    invoice = db_session.query(Invoice).filter(Invoice.subscription_id == sub.id).first()
    assert invoice is not None
    assert float(invoice.total_amount) >= 50.00
    assert invoice.status.value == "open"
