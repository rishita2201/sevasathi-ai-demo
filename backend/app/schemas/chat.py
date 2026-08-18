from typing import List, Optional, Any, Dict
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    language: str = "en"
    simple_mode: bool = False   # "Explain Like I'm New to Business" toggle


class SourceCitation(BaseModel):
    title: str
    department: str
    source: str
    source_url: Optional[str] = None
    is_verified_source: str = "verified"   # verified | demo


class RecommendedAction(BaseModel):
    title: str
    priority: str = "medium"      # low/medium/high/critical
    estimated_effort: str = "15-30 mins"
    deadline: Optional[str] = None
    action_type: str = "generic"  # apply/check_eligibility/view_documents/add_reminder/explain/translate


class SchemeRecommendationOut(BaseModel):
    scheme_id: str
    name: str
    short_code: Optional[str] = None
    match_score: int
    reasons: List[str] = []


class AIResponse(BaseModel):
    intent: str
    answer: str
    confidence: str                 # High | Medium | Low
    sources: List[SourceCitation] = []
    recommended_actions: List[RecommendedAction] = []
    scheme_recommendations: List[SchemeRecommendationOut] = []
    documents_required: List[str] = []
    deadlines: List[str] = []
    warnings: List[str] = []
    language: str = "en"
    session_id: str


class ChatMessageOut(BaseModel):
    id: str
    role: str
    content: str
    intent: Optional[str] = None
    confidence: Optional[str] = None
    sources: List[Dict[str, Any]] = []
    recommended_actions: List[Dict[str, Any]] = []

    class Config:
        from_attributes = True


class ChatSessionOut(BaseModel):
    id: str
    title: str
    language: str

    class Config:
        from_attributes = True
