import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship

from app.database.session import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_id)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    preferred_language = Column(String, default="en")
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    business_profile = relationship("BusinessProfile", back_populates="user", uselist=False)
    chat_sessions = relationship("ChatSession", back_populates="user")
    documents = relationship("Document", back_populates="user")
    notifications = relationship("Notification", back_populates="user")


class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    business_name = Column(String, nullable=False)
    industry = Column(String, nullable=False)          # e.g. Textile Manufacturing
    business_type = Column(String, nullable=False)      # e.g. Manufacturing / Trading / Services
    state = Column(String, nullable=False)
    district = Column(String, nullable=True)
    employees = Column(Integer, default=0)
    annual_turnover_lakh = Column(Float, default=0.0)   # in INR lakh
    age_years = Column(Integer, default=0)              # age of business
    owner_gender = Column(String, nullable=True)
    owner_age = Column(Integer, nullable=True)
    registration_status = Column(String, default="unregistered")  # unregistered/udyam/gst/both
    udyam_number = Column(String, nullable=True)
    gstin = Column(String, nullable=True)

    user = relationship("User", back_populates="business_profile")
