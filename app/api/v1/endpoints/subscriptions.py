"""API Endpoints for Customers and Subscriptions."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.billing import Customer, Subscription, AuditLog, Invoice, BillingCycle, LineItemType, InvoiceStatus
from app.schemas.billing import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    SubscriptionCreate,
    SubscriptionResponse,
    SubscriptionPlanChange,
    SubscriptionCancel,
    InvoiceResponse,
    InvoiceGenerateRequest,
    BillingCycleResponse,
    AuditLogResponse,
)
from app.services.subscription_service import (
    create_customer_subscription,
    change_subscription_plan,
    pause_subscription,
    resume_subscription,
    cancel_subscription,
)
from app.services.invoice_engine import create_invoice

router = APIRouter(tags=["Customers & Subscriptions"])


# -------------------------------------------------------------
# Customer Management
# -------------------------------------------------------------
@router.post("/customers", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(customer_in: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer profile."""
    existing = db.query(Customer).filter(Customer.email == customer_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Customer with this email already exists")

    customer = Customer(
        email=customer_in.email,
        name=customer_in.name,
        company=customer_in.company,
        currency=customer_in.currency,
        metadata_info=customer_in.metadata_info,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.get("/customers", response_model=List[CustomerResponse])
def list_customers(db: Session = Depends(get_db)):
    """List all customers."""
    return db.query(Customer).all()


@router.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get customer by ID."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.put("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, customer_update: CustomerUpdate, db: Session = Depends(get_db)):
    """Update customer profile information."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    old_state = {"name": customer.name, "company": customer.company, "currency": customer.currency}
    update_data = customer_update.model_dump(exclude_unset=True)

    for field, val in update_data.items():
        setattr(customer, field, val)

    audit = AuditLog(
        entity_name="customers",
        entity_id=customer.id,
        action="customer_updated",
        old_state=old_state,
        new_state=update_data,
        performed_by="customer_api",
        metadata_info={},
    )
    db.add(audit)
    db.commit()
    db.refresh(customer)
    return customer


# -------------------------------------------------------------
# Subscription Management
# -------------------------------------------------------------
@router.post("/subscriptions", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def create_subscription(sub_in: SubscriptionCreate, db: Session = Depends(get_db)):
    """Create customer subscription (supports trial configuration)."""
    return create_customer_subscription(
        db=db,
        customer_id=sub_in.customer_id,
        plan_id=sub_in.plan_id,
        start_with_trial=sub_in.start_with_trial,
        custom_trial_days=sub_in.custom_trial_days,
    )


@router.get("/subscriptions", response_model=List[SubscriptionResponse])
def list_subscriptions(
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    db: Session = Depends(get_db),
):
    """List subscriptions with optional customer filtering."""
    query = db.query(Subscription)
    if customer_id:
        query = query.filter(Subscription.customer_id == customer_id)
    return query.order_by(Subscription.id.desc()).all()


@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get subscription details by ID."""
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return sub


@router.post("/subscriptions/{subscription_id}/change-plan", response_model=SubscriptionResponse)
def change_plan_endpoint(
    subscription_id: int,
    payload: SubscriptionPlanChange,
    db: Session = Depends(get_db),
):
    """Change subscription plan with proration computation."""
    return change_subscription_plan(
        db,
        subscription_id=subscription_id,
        new_plan_id=payload.new_plan_id,
        apply_proration=payload.apply_proration,
    )


@router.post("/subscriptions/{subscription_id}/pause", response_model=SubscriptionResponse)
def pause_subscription_endpoint(subscription_id: int, db: Session = Depends(get_db)):
    """Pause an active subscription."""
    return pause_subscription(db, subscription_id=subscription_id)


@router.post("/subscriptions/{subscription_id}/resume", response_model=SubscriptionResponse)
def resume_subscription_endpoint(subscription_id: int, db: Session = Depends(get_db)):
    """Resume a paused subscription."""
    return resume_subscription(db, subscription_id=subscription_id)


@router.post("/subscriptions/{subscription_id}/cancel", response_model=SubscriptionResponse)
def cancel_subscription_endpoint(
    subscription_id: int,
    cancel_in: SubscriptionCancel,
    db: Session = Depends(get_db),
):
    """Cancel subscription immediately or at the end of the billing cycle (with optional unused period refund)."""
    return cancel_subscription(
        db,
        subscription_id=subscription_id,
        immediate=cancel_in.immediate,
        reason=cancel_in.reason,
        refund_unused_period=cancel_in.refund_unused_period,
    )


@router.get("/subscriptions/{subscription_id}/cycles", response_model=List[BillingCycleResponse])
def list_subscription_cycles(subscription_id: int, db: Session = Depends(get_db)):
    """List all billing cycles for a subscription."""
    return db.query(BillingCycle).filter(BillingCycle.subscription_id == subscription_id).all()


# -------------------------------------------------------------
# Invoices & Generation Endpoints
# -------------------------------------------------------------
@router.post("/invoices/generate", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
def generate_invoice_endpoint(
    req: InvoiceGenerateRequest,
    db: Session = Depends(get_db),
):
    """Explicitly generate an invoice for an active subscription."""
    sub = db.query(Subscription).filter(Subscription.id == req.subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    plan = sub.plan
    line_items = [
        {
            "item_type": LineItemType.PLAN_FEE,
            "description": f"{plan.name} periodic subscription fee",
            "quantity": 1,
            "unit_price": float(plan.price),
            "amount": float(plan.price),
        }
    ]

    inv = create_invoice(
        db=db,
        customer_id=sub.customer_id,
        subscription_id=sub.id,
        billing_cycle_id=None,
        line_items_data=line_items,
        tax_rate=req.tax_rate,
        currency=sub.customer.currency or "USD",
        due_days=req.due_days,
        status=InvoiceStatus.OPEN,
    )
    db.commit()
    db.refresh(inv)
    return inv


@router.get("/invoices", response_model=List[InvoiceResponse])
def list_invoices(
    customer_id: Optional[int] = Query(None),
    subscription_id: Optional[int] = Query(None),
    status_filter: Optional[str] = Query(None, description="Filter by status (open, paid, void, uncollectible)"),
    search: Optional[str] = Query(None, description="Search by invoice number"),
    db: Session = Depends(get_db),
):
    """List generated invoices with filters."""
    query = db.query(Invoice)
    if customer_id:
        query = query.filter(Invoice.customer_id == customer_id)
    if subscription_id:
        query = query.filter(Invoice.subscription_id == subscription_id)
    if status_filter:
        query = query.filter(Invoice.status == status_filter.upper())
    if search:
        query = query.filter(Invoice.invoice_number.ilike(f"%{search}%"))
    return query.order_by(Invoice.id.desc()).all()


@router.get("/invoices/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Retrieve an invoice by ID."""
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return inv


@router.get("/audit-logs", response_model=List[AuditLogResponse])
def list_audit_logs(
    entity_name: Optional[str] = Query(None),
    entity_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """List audit log events."""
    query = db.query(AuditLog)
    if entity_name:
        query = query.filter(AuditLog.entity_name == entity_name)
    if entity_id:
        query = query.filter(AuditLog.entity_id == entity_id)
    return query.order_by(AuditLog.id.desc()).limit(100).all()
