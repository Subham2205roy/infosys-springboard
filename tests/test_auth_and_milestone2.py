"""Tests for User Authentication, Plan PUT/DELETE, Customer PUT, and Invoice PDF Generation."""

import uuid
from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.models.billing import Customer, Plan, Subscription, SubscriptionStatus, Invoice
from app.services.invoice_engine import create_invoice

client = TestClient(app)


def test_user_signup_and_signin():
    """Verify Task 3 User Authentication: Signup, Signin, JWT token generation & verification."""
    uid = uuid.uuid4().hex[:8]
    email = f"user_{uid}@example.com"
    password = "MySecurePassword123"
    full_name = "Alex Dev"

    # 1. Signup
    signup_res = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert signup_res.status_code == 201
    signup_data = signup_res.json()
    assert "access_token" in signup_data
    token = signup_data["access_token"]
    assert signup_data["user"]["email"] == email

    # 2. Duplicate signup should fail
    dup_res = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert dup_res.status_code == 400

    # 3. Signin
    signin_res = client.post(
        "/api/v1/auth/signin",
        json={"email": email, "password": password},
    )
    assert signin_res.status_code == 200
    signin_data = signin_res.json()
    assert "access_token" in signin_data

    # 4. Access protected /auth/me
    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email


def test_auth_pages_rendered():
    """Verify HTML pages for /home, /signup, /signin, and /ui/invoices are accessible."""
    assert client.get("/home").status_code == 200
    assert client.get("/signup").status_code == 200
    assert client.get("/signin").status_code == 200
    assert client.get("/ui/invoices").status_code == 200


def test_plan_put_and_delete_apis():
    """Verify Task 5 Plan PUT and DELETE endpoints."""
    uid = uuid.uuid4().hex[:8]
    # Create plan
    plan_data = {
        "name": f"Put Delete Plan {uid}",
        "code": f"pd-plan-{uid}",
        "price": 25.00,
        "billing_interval": "monthly",
    }
    created = client.post("/api/v1/plans/", json=plan_data).json()
    plan_id = created["id"]

    # PUT update
    put_res = client.put(f"/api/v1/plans/{plan_id}", json={"price": 35.00, "name": f"Updated Plan {uid}"})
    assert put_res.status_code == 200
    assert put_res.json()["price"] == 35.00

    # DELETE plan
    del_res = client.delete(f"/api/v1/plans/{plan_id}")
    assert del_res.status_code == 204

    # Confirm deletion
    get_res = client.get(f"/api/v1/plans/{plan_id}")
    assert get_res.status_code == 404


def test_customer_put_api():
    """Verify Task 6 Customer PUT endpoint."""
    uid = uuid.uuid4().hex[:8]
    create_res = client.post(
        "/api/v1/customers",
        json={"email": f"put_cust_{uid}@example.com", "name": "Original Name", "company": "Company A"},
    )
    assert create_res.status_code == 201
    cust_id = create_res.json()["id"]

    # PUT update customer
    update_res = client.put(
        f"/api/v1/customers/{cust_id}",
        json={"name": "Updated Name", "company": "Company B", "currency": "EUR"},
    )
    assert update_res.status_code == 200
    updated = update_res.json()
    assert updated["name"] == "Updated Name"
    assert updated["company"] == "Company B"
    assert updated["currency"] == "EUR"


def test_invoice_generate_and_pdf_download(db_session: Session):
    """Verify Milestone 2 explicit POST /invoices/generate and PDF download."""
    uid = uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc)
    customer = Customer(email=f"pdf_cust_{uid}@example.com", name="PDF Tester")
    plan = Plan(name=f"PDF Plan {uid}", code=f"pdf-plan-{uid}", price=75.00)
    db_session.add_all([customer, plan])
    db_session.commit()

    sub = Subscription(
        customer_id=customer.id,
        plan_id=plan.id,
        status=SubscriptionStatus.ACTIVE,
        current_period_start=now,
        current_period_end=now,
    )
    db_session.add(sub)
    db_session.commit()

    # 1. Explicitly trigger POST /invoices/generate
    gen_res = client.post(
        "/api/v1/invoices/generate",
        json={"subscription_id": sub.id, "tax_rate": 0.08, "due_days": 10},
    )
    assert gen_res.status_code == 201
    inv_data = gen_res.json()
    assert inv_data["invoice_number"].startswith("INV-")
    assert float(inv_data["subtotal"]) == 75.00
    assert float(inv_data["tax"]) == 6.00
    assert float(inv_data["total_amount"]) == 81.00

    # 2. Download generated PDF
    pdf_res = client.get(f"/api/v1/payments/invoices/{inv_data['id']}/pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF-")  # Valid PDF header
