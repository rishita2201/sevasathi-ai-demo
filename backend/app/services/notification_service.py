from datetime import datetime
from sqlalchemy.orm import Session

from app.models.notification import Notification


def push_notification(db: Session, user_id: str, title: str, message: str, level: str = "info"):
    notif = Notification(user_id=user_id, title=title, message=message, level=level)
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def generate_deadline_notifications(db: Session, user_id: str, compliance_items):
    """Given a user's compliance items (with .deadlines), create/refresh notifications."""
    now = datetime.utcnow()
    for item in compliance_items:
        for deadline in item.deadlines:
            if deadline.completed:
                continue
            days_left = (deadline.due_date - now).days
            if days_left <= 2:
                push_notification(
                    db, user_id,
                    title=f"{item.title} deadline in {max(days_left, 0)} day(s)",
                    message=f"{item.title} is due on {deadline.due_date.strftime('%d %b %Y')}.",
                    level="critical",
                )
            elif days_left <= 30 and item.category.lower() in ("licensing", "registration"):
                push_notification(
                    db, user_id,
                    title=f"{item.title} expires in {days_left} days",
                    message=f"Renew {item.title} before {deadline.due_date.strftime('%d %b %Y')}.",
                    level="warning",
                )
