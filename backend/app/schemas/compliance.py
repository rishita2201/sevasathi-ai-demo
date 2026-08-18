from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel


class ComplianceDeadlineOut(BaseModel):
    id: str
    due_date: datetime
    completed: bool
    recommended_action: Optional[str] = None

    class Config:
        from_attributes = True


class ComplianceItemOut(BaseModel):
    id: str
    title: str
    category: str
    description: str
    frequency: str
    responsible_person: str
    documents_required: List[str] = []
    source: Optional[str] = None
    is_demo_data: bool
    status: str
    priority: str
    deadlines: List[ComplianceDeadlineOut] = []

    class Config:
        from_attributes = True


class ComplianceItemCreate(BaseModel):
    title: str
    category: str
    description: str
    frequency: str = "one-time"
    documents_required: List[str] = []
    due_date: Optional[datetime] = None
    priority: str = "medium"


class RiskAssessmentOut(BaseModel):
    score: int
    risk_level: str  # LOW/MEDIUM/HIGH/CRITICAL
    reasons: List[str]
    recommendations: List[str]
    breakdown: Dict[str, int]


class DocumentAnalysisOut(BaseModel):
    document_id: str
    filename: str
    document_type: Optional[str] = None
    summary: Optional[str] = None
    important_dates: List[str] = []
    detected_obligations: List[str] = []
    action_items: List[str] = []
    entities: Dict[str, Any] = {}
    risk_level: str = "LOW"
    confidence: str = "medium"

    class Config:
        from_attributes = True
