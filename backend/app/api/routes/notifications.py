from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User, BusinessProfile
from app.models.notification import Notification
from app.schemas.profile import BusinessProfileIn, BusinessProfileOut

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("")
def list_notifications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Notification).filter(Notification.user_id == user.id).order_by(
        Notification.created_at.desc()).all()


@router.put("/{notification_id}/read")
def mark_read(notification_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    notif = db.query(Notification).filter(Notification.id == notification_id,
                                           Notification.user_id == user.id).first()
    if notif:
        notif.is_read = True
        db.commit()
    return {"ok": True}


profile_router = APIRouter(prefix="/api/profile", tags=["profile"])


@profile_router.get("", response_model=BusinessProfileOut | None)
def get_profile(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return user.business_profile


@profile_router.put("", response_model=BusinessProfileOut)
def update_profile(payload: BusinessProfileIn, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    profile = user.business_profile
    if not profile:
        profile = BusinessProfile(user_id=user.id, **payload.model_dump())
        db.add(profile)
    else:
        for k, v in payload.model_dump().items():
            setattr(profile, k, v)
    db.commit()
    db.refresh(profile)
    return profile
