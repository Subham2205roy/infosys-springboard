"""Subscription state machine with transition rules and timestamp updates."""

from datetime import datetime, timezone
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session

from app.models.billing import (
    Subscription,
    SubscriptionStatus,
    AuditLog,
)


class InvalidStateTransitionError(Exception):
    """Raised when an illegal subscription state transition is attempted."""
    pass


# Valid state machine transitions as required:
# trial -> active -> past_due -> cancelled
# trial -> cancelled
# Also pause/resume if needed for subscription management
VALID_TRANSITIONS: Dict[SubscriptionStatus, set[SubscriptionStatus]] = {
    SubscriptionStatus.TRIAL: {
        SubscriptionStatus.ACTIVE,
        SubscriptionStatus.CANCELLED,
    },
    SubscriptionStatus.ACTIVE: {
        SubscriptionStatus.PAST_DUE,
        SubscriptionStatus.PAUSED,
        SubscriptionStatus.CANCELLED,
    },
    SubscriptionStatus.PAST_DUE: {
        SubscriptionStatus.ACTIVE,     # e.g., if payment succeeded
        SubscriptionStatus.CANCELLED,  # non-payment cancellation
    },
    SubscriptionStatus.PAUSED: {
        SubscriptionStatus.ACTIVE,
        SubscriptionStatus.CANCELLED,
    },
    SubscriptionStatus.CANCELLED: set(),  # Terminal state
}


def can_transition(current_status: SubscriptionStatus, target_status: SubscriptionStatus) -> bool:
    """Check if transition from current_status to target_status is permitted."""
    allowed = VALID_TRANSITIONS.get(current_status, set())
    return target_status in allowed


def transition_subscription_state(
    db: Session,
    subscription: Subscription,
    target_status: SubscriptionStatus,
    performed_by: str = "system",
    reason: Optional[str] = None,
    extra_meta: Optional[Dict[str, Any]] = None,
) -> Subscription:
    """
    Executes a valid state machine transition on the given subscription.
    Updates the relevant timestamps and writes an immutable entry into audit_logs.
    """
    current_status = subscription.status

    if current_status == target_status:
        return subscription

    if not can_transition(current_status, target_status):
        raise InvalidStateTransitionError(
            f"Invalid subscription state transition from '{current_status.value}' to '{target_status.value}'."
        )

    now = datetime.now(timezone.utc)
    old_state = {"status": current_status.value}

    # Update appropriate timestamps
    if target_status == SubscriptionStatus.ACTIVE:
        subscription.activated_at = now
    elif target_status == SubscriptionStatus.PAUSED:
        subscription.paused_at = now
    elif target_status == SubscriptionStatus.ACTIVE and current_status == SubscriptionStatus.PAUSED:
        subscription.resumed_at = now
    elif target_status == SubscriptionStatus.PAST_DUE:
        subscription.past_due_at = now
    elif target_status == SubscriptionStatus.CANCELLED:
        subscription.cancelled_at = now

    subscription.status = target_status
    new_state = {"status": target_status.value}

    # Record Audit Log
    meta = extra_meta or {}
    if reason:
        meta["reason"] = reason

    audit = AuditLog(
        entity_name="subscriptions",
        entity_id=subscription.id,
        action=f"transition_{current_status.value}_to_{target_status.value}",
        old_state=old_state,
        new_state=new_state,
        performed_by=performed_by,
        metadata_info=meta,
    )
    db.add(audit)
    db.flush()

    return subscription
