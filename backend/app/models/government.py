from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON

from app.database.session import Base
from app.models.user import gen_id


class GovernmentService(Base):
    __tablename__ = "government_services"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False, index=True)  # Business, Education, Healthcare...
    description = Column(Text, nullable=False)
    eligibility = Column(Text, nullable=False)
    documents_required = Column(JSON, default=list)
    process_steps = Column(JSON, default=list)
    department = Column(String, nullable=False)
    source = Column(String, nullable=False)          # e.g. "Government of India"
    source_url = Column(String, nullable=True)
    is_verified_source = Column(String, default="verified")  # verified | demo
    created_at = Column(DateTime, default=datetime.utcnow)


class GovernmentScheme(Base):
    __tablename__ = "government_schemes"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    short_code = Column(String, nullable=True)  # e.g. PMEGP
    category = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    benefits = Column(Text, nullable=False)
    eligibility_rules = Column(JSON, default=dict)  # structured, used by rule engine
    documents_required = Column(JSON, default=list)
    how_to_apply = Column(Text, nullable=False)
    department = Column(String, nullable=False)
    source = Column(String, nullable=False)
    source_url = Column(String, nullable=True)
    is_verified_source = Column(String, default="verified")
    created_at = Column(DateTime, default=datetime.utcnow)
