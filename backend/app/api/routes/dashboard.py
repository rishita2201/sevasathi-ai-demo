from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.compliance import ComplianceItem
from app.models.document import Document
from app.models.chat import ChatSession
from app.models.notification import Notification
from app.models.government import GovernmentScheme
from app.services.compliance_engine import score_compliance
from app.services.scheme_engine import recommend_schemes

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def get_dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    now = datetime.utcnow()

    compliance_items = db.query(ComplianceItem).filter(ComplianceItem.user_id == user.id).all()
    payload = []
    for item in compliance_items:
        nearest_due = min((d.due_date for d in item.deadlines if not d.completed), default=None)
        payload.append({"title": item.title, "status": item.status, "priority": item.priority,
                         "category": item.category, "due_date": nearest_due})
    risk = score_compliance(payload)

    upcoming = [p for p in payload if p["status"] in ("upcoming", "at_risk")]
    overdue = [p for p in payload if p["status"] == "overdue"]
    completed = [p for p in payload if p["status"] == "completed"]

    scheme_recs = []
    if user.business_profile:
        profile = {
            "business_type": user.business_profile.business_type,
            "annual_turnover_lakh": user.business_profile.annual_turnover_lakh,
            "employees": user.business_profile.employees,
            "age_years": user.business_profile.age_years,
            "state": user.business_profile.state,
            "owner_gender": user.business_profile.owner_gender,
        }
        schemes = [s.__dict__ for s in db.query(GovernmentScheme).all()]
        scheme_recs = recommend_schemes(schemes, profile, top_n=3)

    documents = db.query(Document).filter(Document.user_id == user.id).all()
    expiring_docs = [d for d in documents if d.extraction and d.extraction.risk_level in ("HIGH", "CRITICAL")]

    recent_sessions = db.query(ChatSession).filter(ChatSession.user_id == user.id).order_by(
        ChatSession.created_at.desc()).limit(5).all()

    unread_notifications = db.query(Notification).filter(
        Notification.user_id == user.id, Notification.is_read == False).count()  # noqa: E712

    return {
        "greeting_name": user.full_name.split(" ")[0],
        "government_services": {
            "eligible_schemes": len(scheme_recs),
            "recommended_schemes": scheme_recs,
        },
        "msme_compliance": {
            "upcoming_deadlines": len(upcoming),
            "overdue_items": len(overdue),
            "completed_items": len(completed),
            "compliance_health": risk,
        },
        "ai_assistant": {
            "recent_conversations": [{"id": s.id, "title": s.title} for s in recent_sessions],
        },
        "documents": {
            "total_uploaded": len(documents),
            "requiring_attention": len(expiring_docs),
        },
        "notifications": {"unread": unread_notifications},
    }
