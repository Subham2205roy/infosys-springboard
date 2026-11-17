"""Celery background tasks for billing cycle execution and invoice generation with line items."""

from datetime import datetime, timezone, timedelta
import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.core.database import SessionLocal
from app.models.billing import (
    Subscription,
    SubscriptionStatus,
    BillingCycle,
    Invoice,
    InvoiceStatus,
    LineItemType,
    AuditLog,
)
from app.services.subscription_state_machine import transition_subscription_state
from app.services.subscription_service import compute_period_end
from app.services.invoice_engine import create_invoice

logger = logging.getLogger(__name__)


def generate_invoice_for_cycle(db: Session, subscription: Subscription, cycle: BillingCycle) -> Invoice:
    """Generate and link itemized invoice for a subscription billing cycle."""
    line_items = [
        {
            "item_type": LineItemType.PLAN_FEE,
            "description": f"{subscription.plan.name} periodic subscription fee",
            "quantity": 1,
            "unit_price": float(subscription.plan.price),
            "amount": float(subscription.plan.price),
            "metadata_info": {
                "billing_interval": subscription.plan.billing_interval.value,
                "cycle_start": cycle.cycle_start.isoformat(),
                "cycle_end": cycle.cycle_end.isoformat(),
            },
        }
    ]

    invoice = create_invoice(
        db=db,
        customer_id=subscription.customer_id,
        subscription_id=subscription.id,
        billing_cycle_id=cycle.id,
        line_items_data=line_items,
        tax_rate=0.05,  # 5% tax applied
        currency=subscription.customer.currency or "USD",
        due_days=7,
        status=InvoiceStatus.OPEN,
    )
    cycle.is_invoiced = True
    db.flush()
    return invoice


@celery_app.task(name="app.tasks.billing_tasks.process_billing_cycles_task")
def process_billing_cycles_task() -> Dict[str, Any]:
    """
    Billing cycle engine task:
    Scans active subscriptions that have reached or passed their current renewal date (current_period_end <= now).
    Triggers invoice generation, advances the cycle, or cancels if scheduled at period end.
    """
    db: Session = SessionLocal()
    processed_count = 0
    invoices_generated = 0
    cancelled_count = 0

    now = datetime.now(timezone.utc)

    try:
        # Find active subscriptions whose renewal date is due
        active_subs: List[Subscription] = (
            db.query(Subscription)
            .filter(
                Subscription.status == SubscriptionStatus.ACTIVE,
                Subscription.current_period_end <= now,
            )
            .all()
        )

        for sub in active_subs:
            processed_count += 1

            # Check if subscription was marked to cancel at period end
            if sub.cancel_at_period_end:
                transition_subscription_state(
                    db,
                    sub,
                    SubscriptionStatus.CANCELLED,
                    performed_by="celery_beat_scheduler",
                    reason="Cancelled at period end as requested by customer",
                )
                cancelled_count += 1
                continue

            # Find un-invoiced cycle or create current cycle
            cycle = (
                db.query(BillingCycle)
                .filter(
                    BillingCycle.subscription_id == sub.id,
                    BillingCycle.is_invoiced == False,
                )
                .first()
            )

            if not cycle:
                cycle = BillingCycle(
                    subscription_id=sub.id,
                    cycle_start=sub.current_period_start,
                    cycle_end=sub.current_period_end,
                    is_invoiced=False,
                )
                db.add(cycle)
                db.flush()

            # Generate invoice for this renewal
            generate_invoice_for_cycle(db, sub, cycle)
            invoices_generated += 1

            # Advance subscription to the next billing period
            next_start = sub.current_period_end
            next_end = compute_period_end(next_start, sub.plan.billing_interval.value)
            sub.current_period_start = next_start
            sub.current_period_end = next_end

            # Create the new upcoming cycle
            new_cycle = BillingCycle(
                subscription_id=sub.id,
                cycle_start=next_start,
                cycle_end=next_end,
                is_invoiced=False,
            )
            db.add(new_cycle)

        db.commit()
        return {
            "status": "success",
            "active_subscriptions_checked": processed_count,
            "invoices_generated": invoices_generated,
            "subscriptions_cancelled_at_period_end": cancelled_count,
        }

    except Exception as exc:
        db.rollback()
        logger.error(f"Error during billing cycle task: {exc}", exc_info=True)
        raise exc
    finally:
        db.close()


@celery_app.task(name="app.tasks.billing_tasks.process_trial_expirations_task")
def process_trial_expirations_task() -> Dict[str, Any]:
    """
    Trial expiration task:
    Transitions expired trials to active (and creates the first billing cycle invoice),
    or sets to past_due / cancelled according to policy.
    """
    db: Session = SessionLocal()
    now = datetime.now(timezone.utc)
    converted_count = 0

    try:
        expired_trials = (
            db.query(Subscription)
            .filter(
                Subscription.status == SubscriptionStatus.TRIAL,
                Subscription.trial_ends_at <= now,
            )
            .all()
        )

        for sub in expired_trials:
            # Transition trial -> active
            transition_subscription_state(
                db,
                sub,
                SubscriptionStatus.ACTIVE,
                performed_by="celery_beat_scheduler",
                reason="Trial period concluded, activated subscription",
            )
            sub.activated_at = now
            sub.current_period_start = now
            sub.current_period_end = compute_period_end(now, sub.plan.billing_interval.value)

            # Create active cycle and generate initial invoice
            cycle = BillingCycle(
                subscription_id=sub.id,
                cycle_start=sub.current_period_start,
                cycle_end=sub.current_period_end,
                is_invoiced=False,
            )
            db.add(cycle)
            db.flush()

            generate_invoice_for_cycle(db, sub, cycle)
            converted_count += 1

        db.commit()
        return {"status": "success", "trials_converted_to_active": converted_count}

    except Exception as exc:
        db.rollback()
        logger.error(f"Error during trial expiration task: {exc}", exc_info=True)
        raise exc
    finally:
        db.close()
