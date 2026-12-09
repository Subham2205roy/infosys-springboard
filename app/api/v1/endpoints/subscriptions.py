"""API Endpoints for Customers and Subscriptions."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_optional_current_user
from app.models.user import User
from app.models.billing import Customer, Subscription, SubscriptionStatus, AuditLog, Invoice, BillingCycle, LineItemType, InvoiceStatus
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
def create_customer(
    customer_in: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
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
        created_by_user_id=current_user.id if current_user else None,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


@router.get("/customers", response_model=List[CustomerResponse])
def list_customers(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """List customers with user data isolation."""
    query = db.query(Customer)
    if current_user:
        if current_user.role == "customer":
            query = query.filter((Customer.user_id == current_user.id) | (Customer.email == current_user.email))
        elif not current_user.is_superuser:
            query = query.filter(Customer.created_by_user_id == current_user.id)
    return query.order_by(Customer.id.desc()).all()


@router.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Get customer by ID with access control."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    if current_user and current_user.role == "customer":
        if customer.user_id != current_user.id and customer.email != current_user.email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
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
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """List subscriptions with tenant/user data isolation."""
    query = db.query(Subscription)
    if current_user:
        if current_user.role == "customer":
            cust_ids = [c.id for c in db.query(Customer.id).filter((Customer.user_id == current_user.id) | (Customer.email == current_user.email)).all()]
            query = query.filter(Subscription.customer_id.in_(cust_ids))
        elif not current_user.is_superuser:
            cust_ids = [c.id for c in db.query(Customer.id).filter(Customer.created_by_user_id == current_user.id).all()]
            query = query.filter(Subscription.customer_id.in_(cust_ids))
    if customer_id:
        query = query.filter(Subscription.customer_id == customer_id)
    return query.order_by(Subscription.id.desc()).all()


@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Get subscription details by ID with access control."""
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    if current_user and current_user.role == "customer":
        cust = db.query(Customer).filter(Customer.id == sub.customer_id).first()
        if cust and cust.user_id != current_user.id and cust.email != current_user.email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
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

    if sub.status == SubscriptionStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Cannot generate an invoice for a cancelled subscription.")

    existing_open = (
        db.query(Invoice)
        .filter(Invoice.subscription_id == sub.id, Invoice.status == InvoiceStatus.OPEN)
        .first()
    )
    if existing_open:
        raise HTTPException(
            status_code=400,
            detail=f"An open unpaid invoice ({existing_open.invoice_number}) already exists for this subscription. Please pay it before generating another.",
        )

    if sub.current_period_start:
        existing_paid_cycle = (
            db.query(Invoice)
            .filter(
                Invoice.subscription_id == sub.id,
                Invoice.status == InvoiceStatus.PAID,
                Invoice.created_at >= sub.current_period_start,
            )
            .first()
        )
        if existing_paid_cycle:
            raise HTTPException(
                status_code=400,
                detail=f"An invoice ({existing_paid_cycle.invoice_number}) has already been generated and paid for the current billing cycle.",
            )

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
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """List generated invoices with user data isolation."""
    query = db.query(Invoice)
    if current_user:
        if current_user.role == "customer":
            cust_ids = [c.id for c in db.query(Customer.id).filter((Customer.user_id == current_user.id) | (Customer.email == current_user.email)).all()]
            query = query.filter(Invoice.customer_id.in_(cust_ids))
        elif not current_user.is_superuser:
            cust_ids = [c.id for c in db.query(Customer.id).filter(Customer.created_by_user_id == current_user.id).all()]
            query = query.filter(Invoice.customer_id.in_(cust_ids))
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
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve an invoice by ID with access control."""
    inv = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if current_user and current_user.role == "customer":
        cust = db.query(Customer).filter(Customer.id == inv.customer_id).first()
        if cust and cust.user_id != current_user.id and cust.email != current_user.email:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return inv
