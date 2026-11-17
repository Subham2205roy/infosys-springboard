"""Service operations for customer subscriptions including proration and unused period refunds."""

from datetime import datetime, timezone, timedelta
from typing import Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import uuid

from app.models.billing import (
    Customer,
    Plan,
    Subscription,
    SubscriptionStatus,
    BillingCycle,
    Invoice,
    InvoiceStatus,
    LineItemType,
    AuditLog,
)
from app.services.subscription_state_machine import (
    transition_subscription_state,
    InvalidStateTransitionError,
)
from app.services.proration_service import (
    calculate_upgrade_proration,
    calculate_unused_period_refund,
)
from app.services.invoice_engine import create_invoice
from app.services.payment_service import process_cancellation_refund


def compute_period_end(start_date: datetime, interval_type: str) -> datetime:
    """Calculate the next renewal date based on monthly or annual billing interval."""
    if interval_type == "annual":
        return start_date + timedelta(days=365)
    return start_date + timedelta(days=30)


def create_customer_subscription(
    db: Session,
    customer_id: int,
    plan_id: int,
    start_with_trial: bool = True,
    custom_trial_days: Optional[int] = None,
) -> Subscription:
    """Creates a new subscription with trial or immediate active status."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    if plan.is_archived:
        raise HTTPException(status_code=400, detail="Cannot subscribe to an archived plan")

    now = datetime.now(timezone.utc)
    trial_days = custom_trial_days if custom_trial_days is not None else plan.trial_period_days

    if start_with_trial and trial_days > 0:
        initial_status = SubscriptionStatus.TRIAL
        trial_starts_at = now
        trial_ends_at = now + timedelta(days=trial_days)
        period_start = now
        period_end = trial_ends_at
        activated_at = None
    else:
        initial_status = SubscriptionStatus.ACTIVE
        trial_starts_at = None
        trial_ends_at = None
        period_start = now
        period_end = compute_period_end(now, plan.billing_interval.value)
        activated_at = now

    sub = Subscription(
        customer_id=customer_id,
        plan_id=plan_id,
        status=initial_status,
        trial_starts_at=trial_starts_at,
        trial_ends_at=trial_ends_at,
        activated_at=activated_at,
        current_period_start=period_start,
        current_period_end=period_end,
        cancel_at_period_end=False,
    )
    db.add(sub)
    db.flush()

    # Create initial billing cycle
    cycle = BillingCycle(
        subscription_id=sub.id,
        cycle_start=period_start,
        cycle_end=period_end,
        is_invoiced=False,
    )
    db.add(cycle)
    db.flush()

    # If activated immediately, create first plan invoice
    if initial_status == SubscriptionStatus.ACTIVE:
        create_invoice(
            db=db,
            customer_id=customer_id,
            subscription_id=sub.id,
            billing_cycle_id=cycle.id,
            line_items_data=[
                {
                    "item_type": LineItemType.PLAN_FEE,
                    "description": f"{plan.name} subscription fee",
                    "quantity": 1,
                    "unit_price": float(plan.price),
                    "amount": float(plan.price),
                }
            ],
            currency=customer.currency or "USD",
        )
        cycle.is_invoiced = True

    audit = AuditLog(
        entity_name="subscriptions",
        entity_id=sub.id,
        action="subscription_created",
        old_state=None,
        new_state={"status": initial_status.value, "plan_id": plan_id},
        performed_by="customer_api",
        metadata_info={"trial_days": trial_days if start_with_trial else 0},
    )
    db.add(audit)
    db.commit()
    db.refresh(sub)
    return sub


def change_subscription_plan(
    db: Session,
    subscription_id: int,
    new_plan_id: int,
    apply_proration: bool = True,
) -> Subscription:
    """
    Change subscription plan with proration calculation:
    When a customer upgrades mid-cycle, computes unused portion of the current plan
    and credits it against the new plan cost for the remainder of the billing period.
    """
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    if sub.status == SubscriptionStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Cannot change plan for a cancelled subscription")

    new_plan = db.query(Plan).filter(Plan.id == new_plan_id).first()
    if not new_plan:
        raise HTTPException(status_code=404, detail="New plan not found")
    if new_plan.is_archived:
        raise HTTPException(status_code=400, detail="Target plan is archived")

    old_plan = sub.plan
    old_plan_id = sub.plan_id
    now = datetime.now(timezone.utc)

    # Perform mid-cycle upgrade proration if active and proration is requested
    if apply_proration and sub.status == SubscriptionStatus.ACTIVE and float(new_plan.price) != float(old_plan.price):
        proration = calculate_upgrade_proration(
            current_plan_price=float(old_plan.price),
            new_plan_price=float(new_plan.price),
            period_start=sub.current_period_start,
            period_end=sub.current_period_end,
            effective_date=now,
        )

        line_items = [
            {
                "item_type": LineItemType.PRORATION_CREDIT,
                "description": f"Unused time on {old_plan.name} ({proration.days_remaining}/{proration.days_total} days remaining)",
                "quantity": 1,
                "unit_price": -proration.unused_credit,
                "amount": -proration.unused_credit,
            },
            {
                "item_type": LineItemType.PRORATION_DEBIT,
                "description": f"Remaining time on {new_plan.name} ({proration.days_remaining}/{proration.days_total} days)",
                "quantity": 1,
                "unit_price": proration.new_plan_charge,
                "amount": proration.new_plan_charge,
            },
        ]

        # Generate proration invoice for the customer
        create_invoice(
            db=db,
            customer_id=sub.customer_id,
            subscription_id=sub.id,
            billing_cycle_id=None,
            line_items_data=line_items,
            currency=sub.customer.currency or "USD",
        )

    sub.plan_id = new_plan_id

    audit = AuditLog(
        entity_name="subscriptions",
        entity_id=sub.id,
        action="plan_changed",
        old_state={"plan_id": old_plan_id},
        new_state={"plan_id": new_plan_id},
        performed_by="customer_api",
        metadata_info={"changed_at": now.isoformat()},
    )
    db.add(audit)
    db.commit()
    db.refresh(sub)
    return sub


def pause_subscription(db: Session, subscription_id: int) -> Subscription:
    """Pause an active subscription."""
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    try:
        transition_subscription_state(db, sub, SubscriptionStatus.PAUSED, performed_by="customer_api")
        db.commit()
        db.refresh(sub)
        return sub
    except InvalidStateTransitionError as e:
        raise HTTPException(status_code=400, detail=str(e))


def resume_subscription(db: Session, subscription_id: int) -> Subscription:
    """Resume a paused subscription."""
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    try:
        transition_subscription_state(db, sub, SubscriptionStatus.ACTIVE, performed_by="customer_api")
        db.commit()
        db.refresh(sub)
        return sub
    except InvalidStateTransitionError as e:
        raise HTTPException(status_code=400, detail=str(e))


def cancel_subscription(
    db: Session,
    subscription_id: int,
    immediate: bool = False,
    reason: Optional[str] = None,
    refund_unused_period: bool = False,
) -> Subscription:
    """
    Cancel subscription immediately or flag for cancellation at period end.
    If immediate=True and refund_unused_period=True, computes unused portion and issues a refund line item.
    """
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    if sub.status == SubscriptionStatus.CANCELLED:
        return sub

    if immediate:
        try:
            now = datetime.now(timezone.utc)
            transition_subscription_state(
                db,
                sub,
                SubscriptionStatus.CANCELLED,
                performed_by="customer_api",
                reason=reason,
            )
            sub.cancel_at_period_end = False

            # Process unused period refund if requested
            if refund_unused_period:
                latest_paid_inv = (
                    db.query(Invoice)
                    .filter(
                        Invoice.subscription_id == sub.id,
                        Invoice.status == InvoiceStatus.PAID,
                    )
                    .order_by(Invoice.id.desc())
                    .first()
                )
                if latest_paid_inv and float(latest_paid_inv.amount_paid) > 0:
                    refund_val = calculate_unused_period_refund(
                        amount_paid=float(latest_paid_inv.amount_paid),
                        period_start=sub.current_period_start,
                        period_end=sub.current_period_end,
                        cancellation_date=now,
                    )
                    if refund_val > 0:
                        process_cancellation_refund(
                            db=db,
                            invoice_id=latest_paid_inv.id,
                            refund_amount=refund_val,
                            reason=f"Unused period refund on cancellation: {reason or ''}",
                        )

            db.commit()
            db.refresh(sub)
            return sub
        except InvalidStateTransitionError as e:
            raise HTTPException(status_code=400, detail=str(e))
    else:
        # End of cycle cancellation flag
        sub.cancel_at_period_end = True
        audit = AuditLog(
            entity_name="subscriptions",
            entity_id=sub.id,
            action="cancel_scheduled_at_period_end",
            old_state={"cancel_at_period_end": False},
            new_state={"cancel_at_period_end": True},
            performed_by="customer_api",
            metadata_info={"reason": reason},
        )
        db.add(audit)
        db.commit()
        db.refresh(sub)
        return sub
