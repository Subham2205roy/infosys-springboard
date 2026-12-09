"""Milestone 3: Audit Log Viewer, Customer Billing Timeline, Subscription Change History & Activity Summary."""

from datetime import datetime, timezone, timedelta
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_optional_current_user
from app.models.user import User
from app.models.billing import (
    Customer,
    Plan,
    Subscription,
    SubscriptionStatus,
    Invoice,
    Payment,
    PaymentStatus,
    AuditLog,
)
from app.schemas.billing import AuditLogResponse

router = APIRouter(tags=["Audit & Billing History"])


def _check_customer_access(db: Session, customer_id: int, current_user: Optional[User]) -> Customer:
    """Fetch customer and enforce tenant/user access control."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    if current_user:
        if current_user.role == "customer":
            if customer.user_id != current_user.id and customer.email != current_user.email:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        elif not current_user.is_superuser and customer.created_by_user_id is not None:
            if customer.created_by_user_id != current_user.id:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return customer


def _parse_date(date_str: Optional[str], end_of_day: bool = False) -> Optional[datetime]:
    """Parse YYYY-MM-DD or ISO datetime string into a UTC-aware datetime."""
    if not date_str:
        return None
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if len(date_str.strip()) <= 10 and end_of_day:
            dt = dt + timedelta(days=1) - timedelta(microseconds=1)
        return dt
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid date format: '{date_str}'. Use YYYY-MM-DD or ISO format.")


@router.get("/audit-logs", response_model=List[AuditLogResponse])
def list_audit_logs(
    customer_id: Optional[int] = Query(None, description="Filter logs related to a specific customer ID"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type (plans, customers, subscriptions, invoices, payments)"),
    entity_name: Optional[str] = Query(None, description="Alias for entity_type"),
    entity_id: Optional[int] = Query(None, description="Filter by specific entity ID"),
    action: Optional[str] = Query(None, description="Filter by action name (e.g. plan_changed, payment_succeeded)"),
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Audit Log Viewer API with filtering by Customer, Entity Type, Action, Date Range,
    and automatic multi-tenant data isolation.
    """
    query = db.query(AuditLog)

    effective_entity = entity_type or entity_name
    if effective_entity:
        query = query.filter(AuditLog.entity_name.ilike(f"%{effective_entity}%"))
    if entity_id is not None:
        query = query.filter(AuditLog.entity_id == entity_id)
    if action:
        query = query.filter(AuditLog.action.ilike(f"%{action}%"))

    start_dt = _parse_date(start_date, end_of_day=False)
    end_dt = _parse_date(end_date, end_of_day=True)
    if start_dt:
        query = query.filter(AuditLog.created_at >= start_dt)
    if end_dt:
        query = query.filter(AuditLog.created_at <= end_dt)

    logs = query.order_by(AuditLog.id.desc()).limit(250).all()

    # Determine allowed customer IDs for isolation or explicit customer_id filter
    scoped_cust_ids: Optional[set] = None
    if customer_id is not None:
        _check_customer_access(db, customer_id, current_user)
        scoped_cust_ids = {customer_id}
    elif current_user and not current_user.is_superuser:
        if current_user.role == "customer":
            custs = db.query(Customer.id).filter(
                (Customer.user_id == current_user.id) | (Customer.email == current_user.email)
            ).all()
        else:
            custs = db.query(Customer.id).filter(Customer.created_by_user_id == current_user.id).all()
        scoped_cust_ids = {c.id for c in custs}

    if scoped_cust_ids is not None:
        if not scoped_cust_ids:
            return []
        sub_ids = {s.id for s in db.query(Subscription.id).filter(Subscription.customer_id.in_(scoped_cust_ids)).all()}
        inv_ids = {i.id for i in db.query(Invoice.id).filter(Invoice.customer_id.in_(scoped_cust_ids)).all()}

        filtered_logs = []
        for log in logs:
            if log.entity_name == "customers" and log.entity_id in scoped_cust_ids:
                filtered_logs.append(log)
            elif log.entity_name == "subscriptions" and log.entity_id in sub_ids:
                filtered_logs.append(log)
            elif log.entity_name in ("invoices", "payments") and log.entity_id in inv_ids:
                filtered_logs.append(log)
        return filtered_logs

    return logs


@router.get("/customers/{customer_id}/billing-history")
def get_customer_billing_history(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    """
    Customer Billing Timeline API:
    Fetches customer, subscriptions, invoices, payments, refunds, and plan changes,
    returning a unified chronological history.
    """
    customer = _check_customer_access(db, customer_id, current_user)

    plans_by_id = {p.id: p for p in db.query(Plan).all()}
    subs = db.query(Subscription).filter(Subscription.customer_id == customer.id).all()
    sub_ids = [s.id for s in subs]
    invoices = db.query(Invoice).filter(Invoice.customer_id == customer.id).all()
    payments = db.query(Payment).filter(Payment.customer_id == customer.id).all()

    timeline: List[Dict[str, Any]] = []

    # 1. Customer created
    if customer.created_at:
        timeline.append({
            "timestamp": customer.created_at.isoformat(),
            "event_type": "customer_created",
            "title": "Customer Account Registered",
            "description": f"{customer.name} ({customer.company or customer.email})",
            "entity_type": "customers",
            "entity_id": customer.id,
            "performed_by": "system",
        })

    # 2. Subscriptions created
    for s in subs:
        plan_name = plans_by_id[s.plan_id].name if s.plan_id in plans_by_id else f"Plan #{s.plan_id}"
        if s.created_at:
            timeline.append({
                "timestamp": s.created_at.isoformat(),
                "event_type": "subscription_created",
                "title": "Subscription Created",
                "description": f"Subscribed to {plan_name} (Sub #{s.id}, Status: {s.status.value.upper()})",
                "entity_type": "subscriptions",
                "entity_id": s.id,
                "performed_by": "system",
            })

    # 3. Subscription Audit Events (Plan changes, Pause, Resume, Cancel)
    if sub_ids:
        sub_logs = (
            db.query(AuditLog)
            .filter(AuditLog.entity_name == "subscriptions", AuditLog.entity_id.in_(sub_ids))
            .all()
        )
        for log in sub_logs:
            if log.action == "plan_changed":
                old_pid = (log.old_state or {}).get("plan_id")
                new_pid = (log.new_state or {}).get("plan_id")
                old_name = plans_by_id[old_pid].name if old_pid in plans_by_id else f"Plan #{old_pid}"
                new_name = plans_by_id[new_pid].name if new_pid in plans_by_id else f"Plan #{new_pid}"
                title = f"Upgraded/Changed to {new_name}"
                desc = f"{old_name} → {new_name} (Sub #{log.entity_id})"
            elif log.action == "subscription_cancelled":
                title = "Subscription Cancelled"
                desc = f"Sub #{log.entity_id} cancelled"
            else:
                title = log.action.replace("_", " ").title()
                desc = f"Sub #{log.entity_id} updated"

            timeline.append({
                "timestamp": log.created_at.isoformat() if log.created_at else datetime.now(timezone.utc).isoformat(),
                "event_type": log.action,
                "title": title,
                "description": desc,
                "entity_type": "subscriptions",
                "entity_id": log.entity_id,
                "performed_by": log.performed_by or "system",
            })

    # 4. Invoices generated
    for inv in invoices:
        if inv.created_at:
            timeline.append({
                "timestamp": inv.created_at.isoformat(),
                "event_type": "invoice_generated",
                "title": "Invoice Generated",
                "description": f"{inv.invoice_number} · {inv.currency} {float(inv.total_amount):.2f} ({inv.status.value.upper()})",
                "entity_type": "invoices",
                "entity_id": inv.id,
                "performed_by": "billing_engine",
            })

    # 5. Payments & Refunds
    for p in payments:
        if p.status == PaymentStatus.SUCCEEDED:
            ev_type, title = "payment_received", "Payment Received"
        elif p.status == PaymentStatus.FAILED:
            ev_type, title = "payment_failed", "Payment Failed"
        elif p.status == PaymentStatus.REFUNDED:
            ev_type, title = "refund_issued", "Refund Issued"
        else:
            ev_type, title = "payment_pending", "Payment Pending"

        timeline.append({
            "timestamp": p.created_at.isoformat() if p.created_at else datetime.now(timezone.utc).isoformat(),
            "event_type": ev_type,
            "title": title,
            "description": f"{p.transaction_reference} · {p.currency} {float(p.amount):.2f}",
            "entity_type": "payments",
            "entity_id": p.id,
            "performed_by": "payment_gateway",
        })

    timeline.sort(key=lambda item: item["timestamp"])

    return {
        "customer_id": customer.id,
        "customer_name": customer.name,
        "company": customer.company,
        "email": customer.email,
        "timeline": timeline,
    }


@router.get("/subscriptions/{subscription_id}/history")
def get_subscription_history(
    subscription_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    """
    Subscription Change History API:
    Returns the current plan, status, and chronological plan changes (e.g. Basic -> Pro -> Enterprise).
    """
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")

    _check_customer_access(db, sub.customer_id, current_user)

    plans_by_id = {p.id: p for p in db.query(Plan).all()}
    current_plan = plans_by_id.get(sub.plan_id)

    logs = (
        db.query(AuditLog)
        .filter(AuditLog.entity_name == "subscriptions", AuditLog.entity_id == sub.id)
        .order_by(AuditLog.id.asc())
        .all()
    )

    plan_changes = []
    lifecycle_events = []

    for log in logs:
        lifecycle_events.append({
            "action": log.action,
            "old_state": log.old_state,
            "new_state": log.new_state,
            "performed_by": log.performed_by or "system",
            "timestamp": log.created_at.isoformat() if log.created_at else None,
        })
        if log.action == "plan_changed":
            old_pid = (log.old_state or {}).get("plan_id")
            new_pid = (log.new_state or {}).get("plan_id")
            old_name = plans_by_id[old_pid].name if old_pid in plans_by_id else f"Plan #{old_pid}"
            new_name = plans_by_id[new_pid].name if new_pid in plans_by_id else f"Plan #{new_pid}"
            plan_changes.append({
                "from_plan": old_name,
                "to_plan": new_name,
                "transition": f"{old_name} → {new_name}",
                "changed_at": log.created_at.isoformat() if log.created_at else None,
                "performed_by": log.performed_by or "system",
            })

    return {
        "subscription_id": sub.id,
        "customer_id": sub.customer_id,
        "status": sub.status.value,
        "current_plan": {
            "id": current_plan.id if current_plan else sub.plan_id,
            "name": current_plan.name if current_plan else f"Plan #{sub.plan_id}",
            "price": float(current_plan.price) if current_plan else 0.0,
            "billing_interval": current_plan.billing_interval.value if current_plan else "monthly",
        },
        "plan_changes": plan_changes,
        "lifecycle_events": lifecycle_events,
    }


@router.get("/customers/{customer_id}/activity-summary")
def get_customer_activity_summary(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
) -> Dict[str, Any]:
    """
    Customer Activity Summary API:
    Returns total invoices, successful payments, failed payments, refunds, and active subscriptions.
    """
    customer = _check_customer_access(db, customer_id, current_user)

    invoices = db.query(Invoice).filter(Invoice.customer_id == customer.id).all()
    payments = db.query(Payment).filter(Payment.customer_id == customer.id).all()
    subs = db.query(Subscription).filter(Subscription.customer_id == customer.id).all()

    succeeded_payments = [p for p in payments if p.status == PaymentStatus.SUCCEEDED]
    failed_payments = [p for p in payments if p.status == PaymentStatus.FAILED]
    refunded_payments = [p for p in payments if p.status == PaymentStatus.REFUNDED]

    total_refunded_amount = sum(float(i.amount_refunded or 0) for i in invoices)
    refund_count = len(refunded_payments) if refunded_payments else (1 if total_refunded_amount > 0 else 0)
    # Count individual invoices with refunds if no explicit refund payment rows exist
    if not refunded_payments:
        refund_count = sum(1 for i in invoices if float(i.amount_refunded or 0) > 0)

    return {
        "customer_id": customer.id,
        "customer_name": customer.name,
        "total_invoices": len(invoices),
        "total_paid": len(succeeded_payments),
        "total_amount_paid": round(sum(float(p.amount or 0) for p in succeeded_payments), 2),
        "failed_payments": len(failed_payments),
        "refunds": refund_count,
        "active_subscriptions": sum(1 for s in subs if s.status == SubscriptionStatus.ACTIVE),
    }
