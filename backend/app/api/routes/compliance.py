from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.compliance import ComplianceItem, ComplianceDeadline
from app.schemas.compliance import ComplianceItemOut, ComplianceItemCreate, RiskAssessmentOut
from app.services.compliance_engine import score_compliance

router = APIRouter(prefix="/api/compliance", tags=["compliance"])


def _update_statuses(items: list[ComplianceItem]):
    now = datetime.utcnow()
    for item in items:
        if item.status == "completed":
            continue
        upcoming_deadlines = [d for d in item.deadlines if not d.completed]
        if not upcoming_deadlines:
            continue
        nearest = min(upcoming_deadlines, key=lambda d: d.due_date)
        if nearest.due_date < now:
            item.status = "overdue"
        elif (nearest.due_date - now).days <= 3:
            item.status = "at_risk"
        else:
            item.status = "upcoming"


@router.get("", response_model=list[ComplianceItemOut])
def list_compliance(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(ComplianceItem).filter(ComplianceItem.user_id == user.id).all()
    _update_statuses(items)
    db.commit()
    return items


@router.post("", response_model=ComplianceItemOut)
def create_compliance(payload: ComplianceItemCreate, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    item = ComplianceItem(
        user_id=user.id, title=payload.title, category=payload.category,
        description=payload.description, frequency=payload.frequency,
        documents_required=payload.documents_required, priority=payload.priority,
        is_demo_data=True,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    if payload.due_date:
        deadline = ComplianceDeadline(compliance_item_id=item.id, due_date=payload.due_date)
        db.add(deadline)
        db.commit()
        db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ComplianceItemOut)
def update_compliance(item_id: str, status: str, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    item = db.query(ComplianceItem).filter(ComplianceItem.id == item_id,
                                            ComplianceItem.user_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Compliance item not found")
    item.status = status
    if status == "completed":
        for d in item.deadlines:
            d.completed = True
            d.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(item)
    return item


@router.get("/calendar")
def compliance_calendar(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(ComplianceItem).filter(ComplianceItem.user_id == user.id).all()
    _update_statuses(items)
    db.commit()
    events = []
    color_map = {"completed": "green", "upcoming": "yellow", "overdue": "red", "at_risk": "yellow"}
    for item in items:
        for deadline in item.deadlines:
            events.append({
                "id": deadline.id, "compliance_item_id": item.id, "title": item.title,
                "category": item.category, "due_date": deadline.due_date.isoformat(),
                "status": "completed" if deadline.completed else item.status,
                "color": "green" if deadline.completed else color_map.get(item.status, "blue"),
                "priority": item.priority, "responsible_person": item.responsible_person,
                "documents_required": item.documents_required, "source": item.source,
            })
    return events


@router.get("/risk", response_model=RiskAssessmentOut)
def compliance_risk(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    items = db.query(ComplianceItem).filter(ComplianceItem.user_id == user.id).all()
    _update_statuses(items)
    db.commit()
    payload = []
    for item in items:
        nearest_due = min((d.due_date for d in item.deadlines if not d.completed), default=None)
        payload.append({
            "title": item.title, "status": item.status, "priority": item.priority,
            "category": item.category, "due_date": nearest_due,
        })
    return score_compliance(payload)
