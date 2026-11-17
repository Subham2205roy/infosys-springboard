"""Proration calculation engine for mid-cycle plan upgrades, downgrades, and cancellations."""

from datetime import datetime, timezone
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ProrationResult:
    unused_credit: float
    new_plan_charge: float
    net_amount: float
    days_total: int
    days_remaining: int
    proration_factor: float


def calculate_upgrade_proration(
    current_plan_price: float,
    new_plan_price: float,
    period_start: datetime,
    period_end: datetime,
    effective_date: Optional[datetime] = None,
) -> ProrationResult:
    """
    Computes proration when a customer changes plans mid-cycle:
    - Calculates the fraction of time remaining in the billing period.
    - Computes unused credit for current plan.
    - Computes charge for new plan for remaining period.
    - Determines net amount due (or credit remaining).
    """
    if effective_date is None:
        effective_date = datetime.now(timezone.utc)

    # Ensure tz-awareness
    if effective_date.tzinfo is None:
        effective_date = effective_date.replace(tzinfo=timezone.utc)
    if period_start.tzinfo is None:
        period_start = period_start.replace(tzinfo=timezone.utc)
    if period_end.tzinfo is None:
        period_end = period_end.replace(tzinfo=timezone.utc)

    total_seconds = max((period_end - period_start).total_seconds(), 1.0)
    remaining_seconds = max(0.0, min((period_end - effective_date).total_seconds(), total_seconds))

    proration_factor = remaining_seconds / total_seconds

    days_total = max(int((period_end - period_start).days), 1)
    days_remaining = max(int((period_end - effective_date).days), 0)

    unused_credit = round(current_plan_price * proration_factor, 2)
    new_plan_charge = round(new_plan_price * proration_factor, 2)
    net_amount = round(new_plan_charge - unused_credit, 2)

    return ProrationResult(
        unused_credit=unused_credit,
        new_plan_charge=new_plan_charge,
        net_amount=net_amount,
        days_total=days_total,
        days_remaining=days_remaining,
        proration_factor=round(proration_factor, 4),
    )


def calculate_unused_period_refund(
    amount_paid: float,
    period_start: datetime,
    period_end: datetime,
    cancellation_date: Optional[datetime] = None,
) -> float:
    """
    Calculates refundable portion of the current period on immediate cancellation.
    """
    if cancellation_date is None:
        cancellation_date = datetime.now(timezone.utc)

    if cancellation_date.tzinfo is None:
        cancellation_date = cancellation_date.replace(tzinfo=timezone.utc)
    if period_start.tzinfo is None:
        period_start = period_start.replace(tzinfo=timezone.utc)
    if period_end.tzinfo is None:
        period_end = period_end.replace(tzinfo=timezone.utc)

    total_seconds = max((period_end - period_start).total_seconds(), 1.0)
    remaining_seconds = max(0.0, min((period_end - cancellation_date).total_seconds(), total_seconds))

    factor = remaining_seconds / total_seconds
    return round(amount_paid * factor, 2)
