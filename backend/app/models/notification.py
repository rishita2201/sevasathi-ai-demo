from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database.session import Base
from app.models.user import gen_id


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    level = Column(String, default="info")   # critical/warning/success/info
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class KnowledgeDocument(Base):
    """Metadata record for each document ingested into the RAG vector store."""
    __tablename__ = "knowledge_documents"

    id = Column(String, primary_key=True, default=gen_id)
    title = Column(String, nullable=False)
    department = Column(String, nullable=False)
    category = Column(String, nullable=False)
    language = Column(String, default="en")
    source = Column(String, nullable=False)
    source_url = Column(String, nullable=True)
    is_verified_source = Column(String, default="verified")  # verified | demo
    last_updated = Column(String, nullable=True)
    chunk_count = Column(String, default="0")
    file_path = Column(String, nullable=True)
    indexed_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, nullable=True)
    action = Column(String, nullable=False)
    details = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
