import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatRequest, AIResponse, ChatSessionOut, ChatMessageOut
from app.rag.pipeline import build_grounded_answer, generate_action_plan
from app.services.scheme_engine import recommend_schemes
from app.models.government import GovernmentScheme
from app.services.intent import Intent

router = APIRouter(prefix="/api/chat", tags=["chat"])


def _get_or_create_session(db: Session, user: User, session_id: str | None, language: str) -> ChatSession:
    if session_id:
        session = db.query(ChatSession).filter(ChatSession.id == session_id,
                                                 ChatSession.user_id == user.id).first()
        if session:
            return session
    session = ChatSession(user_id=user.id, language=language, title="New conversation")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def _profile_dict(user: User) -> dict | None:
    if not user.business_profile:
        return None
    p = user.business_profile
    return {
        "business_name": p.business_name, "industry": p.industry, "business_type": p.business_type,
        "state": p.state, "employees": p.employees, "annual_turnover_lakh": p.annual_turnover_lakh,
        "age_years": p.age_years, "owner_gender": p.owner_gender,
    }


@router.post("", response_model=AIResponse)
async def chat(payload: ChatRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = _get_or_create_session(db, user, payload.session_id, payload.language)
    if session.title == "New conversation":
        session.title = payload.message[:60]

    db.add(ChatMessage(session_id=session.id, role="user", content=payload.message))

    profile = _profile_dict(user)
    result = await build_grounded_answer(payload.message, payload.language, profile, payload.simple_mode)

    actions = generate_action_plan(result["intent"], profile)

    scheme_recs = []
    if result["intent"] == Intent.SCHEME_DISCOVERY.value and profile:
        schemes = [s.__dict__ for s in db.query(GovernmentScheme).all()]
        scheme_recs = recommend_schemes(schemes, profile)

    assistant_msg = ChatMessage(
        session_id=session.id, role="assistant", content=result["answer"],
        intent=result["intent"], confidence=result["confidence"],
        sources=result["sources"], recommended_actions=actions,
        scheme_recommendations=scheme_recs,
    )
    db.add(assistant_msg)
    db.commit()

    return AIResponse(
        intent=result["intent"], answer=result["answer"], confidence=result["confidence"],
        sources=result["sources"], recommended_actions=actions,
        scheme_recommendations=scheme_recs, documents_required=[], deadlines=[],
        warnings=[] if result["confidence"] != "Low" else
        ["This answer has low confidence - please verify with an official source."],
        language=payload.language, session_id=session.id,
    )


@router.post("/stream")
async def chat_stream(payload: ChatRequest, db: Session = Depends(get_db),
                       user: User = Depends(get_current_user)):
    """Streams the LLM tokens as Server-Sent-Events-style chunks for a 'thinking' UI."""
    from app.rag import vectorstore, ollama_client
    from app.services.intent import classify_intent
    from app.core.config import get_settings

    settings = get_settings()
    profile = _profile_dict(user)
    intent = classify_intent(payload.message)
    hits = vectorstore.query(payload.message, top_k=settings.RAG_TOP_K)
    context = "\n\n".join(h["text"] for h in hits[:3]) or "NO_RELEVANT_CONTEXT_FOUND"

    async def event_generator():
        yield f"data: {json.dumps({'type': 'intent', 'value': intent.value})}\n\n"
        try:
            async for chunk in ollama_client.generate_stream(
                f"CONTEXT:\n{context}\n\nQUESTION: {payload.message}\nAnswer in {payload.language}.",
                system="You are SevaSathi AI. Answer only from the given context.",
            ):
                yield f"data: {json.dumps({'type': 'token', 'value': chunk})}\n\n"
        except ollama_client.OllamaUnavailableError:
            yield f"data: {json.dumps({'type': 'error', 'value': 'Ollama is not running locally.'})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/sessions", response_model=list[ChatSessionOut])
def list_sessions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(ChatSession).filter(ChatSession.user_id == user.id).order_by(
        ChatSession.created_at.desc()).all()


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageOut])
def session_messages(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(
        ChatMessage.created_at.asc()).all()
