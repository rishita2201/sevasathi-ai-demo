from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey, Float
from sqlalchemy.orm import relationship

from app.database.session import Base
from app.models.user import gen_id


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)   # pdf/docx/jpg/png
    file_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="documents")
    extraction = relationship("DocumentExtraction", back_populates="document", uselist=False)


class DocumentExtraction(Base):
    __tablename__ = "document_extractions"

    id = Column(String, primary_key=True, default=gen_id)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)

    document_type = Column(String, nullable=True)     # notice/certificate/registration/invoice/other
    summary = Column(Text, nullable=True)
    extracted_text = Column(Text, nullable=True)
    important_dates = Column(JSON, default=list)
    detected_obligations = Column(JSON, default=list)
    action_items = Column(JSON, default=list)
    entities = Column(JSON, default=dict)              # names, registration numbers etc (masked)
    risk_level = Column(String, default="LOW")          # LOW/MEDIUM/HIGH/CRITICAL
    confidence = Column(String, default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("Document", back_populates="extraction")
