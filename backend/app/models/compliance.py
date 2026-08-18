from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, Boolean, Integer
from sqlalchemy.orm import relationship

from app.database.session import Base
from app.models.user import gen_id


class ComplianceItem(Base):
    """
    A recurring or one-off compliance obligation attached to a user's
    business profile (e.g. GST Return, Shops & Establishment Renewal).
    Demo/synthetic rules are clearly flagged via is_demo_data.
    """
    __tablename__ = "compliance_items"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    title = Column(String, nullable=False)
    category = Column(String, nullable=False)   # GST, Labour, Licensing, Environmental, MSME, Tax
    description = Column(Text, nullable=False)
    frequency = Column(String, default="one-time")  # monthly/quarterly/annual/one-time
    responsible_person = Column(String, default="Business Owner")
    documents_required = Column(JSON, default=list)
    source = Column(String, nullable=True)
    is_demo_data = Column(Boolean, default=True)  # ALWAYS true unless sourced from verified official rule
    status = Column(String, default="upcoming")   # upcoming/completed/overdue/at_risk
    priority = Column(String, default="medium")   # low/medium/high/critical
    created_at = Column(DateTime, default=datetime.utcnow)

    deadlines = relationship("ComplianceDeadline", backref="item", cascade="all, delete-orphan")


class ComplianceDeadline(Base):
    __tablename__ = "compliance_deadlines"

    id = Column(String, primary_key=True, default=gen_id)
    compliance_item_id = Column(String, ForeignKey("compliance_items.id"), nullable=False)
    due_date = Column(DateTime, nullable=False)
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime, nullable=True)
    recommended_action = Column(Text, nullable=True)
