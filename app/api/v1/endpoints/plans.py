"""API Endpoints for Plan Management."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.billing import Plan, AuditLog
from app.schemas.billing import PlanCreate, PlanUpdate, PlanResponse

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post("/", response_model=PlanResponse, status_code=status.HTTP_201_CREATED)
def create_plan(plan_in: PlanCreate, db: Session = Depends(get_db)):
    """Create a new subscription plan with pricing, billing interval, and entitlements."""
    existing = db.query(Plan).filter((Plan.code == plan_in.code) | (Plan.name == plan_in.name)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Plan with this code or name already exists")

    plan = Plan(
        name=plan_in.name,
        code=plan_in.code,
        description=plan_in.description,
        price=plan_in.price,
        billing_interval=plan_in.billing_interval,
        trial_period_days=plan_in.trial_period_days,
        feature_entitlements=plan_in.feature_entitlements,
        is_active=plan_in.is_active,
        is_archived=False,
    )
    db.add(plan)
    db.flush()

    audit = AuditLog(
        entity_name="plans",
        entity_id=plan.id,
        action="plan_created",
        old_state=None,
        new_state={"code": plan.code, "price": float(plan.price)},
        performed_by="admin_api",
        metadata_info={},
    )
    db.add(audit)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/", response_model=List[PlanResponse])
def list_plans(
    include_archived: bool = Query(False, description="Include archived plans in listing"),
    db: Session = Depends(get_db),
):
    """Retrieve all subscription plans."""
    query = db.query(Plan)
    if not include_archived:
        query = query.filter(Plan.is_archived == False)
    return query.order_by(Plan.id.asc()).all()


@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific subscription plan by ID."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    return plan


@router.put("/{plan_id}", response_model=PlanResponse)
@router.patch("/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, plan_update: PlanUpdate, db: Session = Depends(get_db)):
    """Update plan attributes (PUT / PATCH)."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    old_data = {"price": float(plan.price), "is_active": plan.is_active, "is_archived": plan.is_archived}
    update_dict = plan_update.model_dump(exclude_unset=True)

    for field, val in update_dict.items():
        setattr(plan, field, val)

    audit = AuditLog(
        entity_name="plans",
        entity_id=plan.id,
        action="plan_updated",
        old_state=old_data,
        new_state=update_dict,
        performed_by="admin_api",
        metadata_info={},
    )
    db.add(audit)
    db.commit()
    db.refresh(plan)
    return plan


@router.patch("/{plan_id}/archive", response_model=PlanResponse)
@router.post("/{plan_id}/archive", response_model=PlanResponse)
def archive_plan(plan_id: int, db: Session = Depends(get_db)):
    """Archive a plan so new customers cannot subscribe to it."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    plan.is_archived = True
    plan.is_active = False

    audit = AuditLog(
        entity_name="plans",
        entity_id=plan.id,
        action="plan_archived",
        old_state={"is_archived": False},
        new_state={"is_archived": True},
        performed_by="admin_api",
        metadata_info={},
    )
    db.add(audit)
    db.commit()
    db.refresh(plan)
    return plan


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    """Soft delete / remove a plan."""
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    audit = AuditLog(
        entity_name="plans",
        entity_id=plan.id,
        action="plan_deleted",
        old_state={"code": plan.code, "is_active": plan.is_active},
        new_state=None,
        performed_by="admin_api",
        metadata_info={},
    )
    db.add(audit)
    db.delete(plan)
    db.commit()
    return None
