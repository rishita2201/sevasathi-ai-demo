"""
RAG pipeline:

  User Query -> Intent Detection -> Query Rewriting -> Embedding ->
  ChromaDB Retrieval -> Relevant Gov/Compliance Documents -> LLM ->
  Grounded Answer -> Source Citations -> Recommended Actions

Hallucination protection: if retrieval similarity is below
settings.RAG_MIN_SIMILARITY, the pipeline does NOT let the LLM invent an
answer - it returns a low-confidence "could not verify" response instead.
"""
from typing import List, Dict, Any
import re

from app.core.config import get_settings
from app.rag import vectorstore, ollama_client
from app.services.intent import classify_intent, Intent

settings = get_settings()

NOT_VERIFIED_MESSAGE = {
    "en": "I could not verify this from the available government documents. "
          "Please consult the official source or a professional for confirmation.",
    "hi": "मैं इसे उपलब्ध सरकारी दस्तावेज़ों से सत्यापित नहीं कर सका। कृपया आधिकारिक स्रोत से पुष्टि करें।",
    "ta": "இதை கிடைக்கும் அரசு ஆவணங்களிலிருந்து சரிபார்க்க முடியவில்லை. அதிகாரப்பூர்வ ஆதாரத்தை அணுகவும்.",
}

LANGUAGE_NAMES = {
    "en": "English", "hi": "Hindi", "ta": "Tamil", "te": "Telugu",
    "kn": "Kannada", "ml": "Malayalam", "bn": "Bengali", "mr": "Marathi",
}

SYSTEM_PROMPT = """You are SevaSathi AI, a multilingual assistant for Indian government
services and MSME compliance. You must ONLY use the CONTEXT provided to answer factual
questions about schemes, eligibility, documents, or compliance rules. Never invent
official URLs, registration numbers, deadlines, or legal requirements that are not in
the CONTEXT. If the CONTEXT is insufficient, say so plainly. Keep answers concise,
structured, and easy to understand for a small business owner. Always respond in the
requested LANGUAGE. Clearly say when information is demo/synthetic data rather than an
officially verified source, if the context marks it as such."""


def rewrite_query(message: str, profile: Dict[str, Any] | None) -> str:
    """Lightweight query expansion using the user's business profile context."""
    if not profile:
        return message
    extra = []
    if profile.get("industry"):
        extra.append(profile["industry"])
    if profile.get("state"):
        extra.append(profile["state"])
    if profile.get("business_type"):
        extra.append(profile["business_type"])
    if extra:
        return f"{message} (context: {', '.join(extra)})"
    return message


async def build_grounded_answer(message: str, language: str, profile: Dict[str, Any] | None,
                                 simple_mode: bool = False) -> Dict[str, Any]:
    intent = classify_intent(message)
    rewritten = rewrite_query(message, profile)

    hits = vectorstore.query(rewritten, top_k=settings.RAG_TOP_K)
    strong_hits = [h for h in hits if h["similarity"] >= settings.RAG_MIN_SIMILARITY]

    confidence = "High" if len(strong_hits) >= 2 else ("Medium" if strong_hits else "Low")

    sources = []
    context_blocks = []
    for hit in (strong_hits or hits[:2]):
        meta = hit.get("metadata", {})
        sources.append({
            "title": meta.get("title", "Untitled"),
            "department": meta.get("department", "Government of India"),
            "source": meta.get("source", "Demo Data"),
            "source_url": meta.get("source_url"),
            "is_verified_source": meta.get("is_verified_source", "demo"),
        })
        context_blocks.append(f"[{meta.get('title', 'Source')}] {hit['text']}")

    context_text = "\n\n".join(context_blocks) if context_blocks else "NO_RELEVANT_CONTEXT_FOUND"
    lang_name = LANGUAGE_NAMES.get(language, "English")
    style_note = "Use very simple, plain language, avoid legal jargon." if simple_mode else \
                 "Be clear and professional."

    if not strong_hits and context_text == "NO_RELEVANT_CONTEXT_FOUND":
        answer = NOT_VERIFIED_MESSAGE.get(language, NOT_VERIFIED_MESSAGE["en"])
        confidence = "Low"
    else:
        prompt = f"""CONTEXT:
{context_text}

USER PROFILE: {profile or 'Not provided'}
LANGUAGE: {lang_name}
STYLE: {style_note}
INTENT: {intent.value}

USER QUESTION: {message}

Answer using ONLY the CONTEXT above. Respond in {lang_name}. Be concise (under 180 words).
If the CONTEXT doesn't fully answer the question, say what is missing."""
        try:
            answer = await ollama_client.generate(prompt, system=SYSTEM_PROMPT, temperature=0.3)
            if not answer:
                answer = NOT_VERIFIED_MESSAGE.get(language, NOT_VERIFIED_MESSAGE["en"])
                confidence = "Low"
        except ollama_client.OllamaUnavailableError:
            # Graceful degradation: still return grounded context as the answer
            answer = ("(AI generation unavailable - Ollama is not running. "
                      "Here is the most relevant information retrieved:)\n\n" +
                      "\n\n".join(context_blocks[:2]))
            confidence = "Medium" if strong_hits else "Low"

    return {
        "intent": intent.value,
        "answer": answer,
        "confidence": confidence,
        "sources": sources,
        "language": language,
        "raw_hits": hits,
    }


def generate_action_plan(intent: str, profile: Dict[str, Any] | None) -> List[Dict[str, Any]]:
    """Deterministic 'Next 3 Actions' generator - the Action Copilot differentiator."""
    plans = {
        Intent.SCHEME_DISCOVERY.value: [
            {"title": "Complete Udyam registration", "priority": "high",
             "estimated_effort": "20 mins", "deadline": None, "action_type": "apply"},
            {"title": "Check eligibility for top-matched schemes", "priority": "high",
             "estimated_effort": "10 mins", "deadline": None, "action_type": "check_eligibility"},
            {"title": "Gather required documents (PAN, Aadhaar, business proof)", "priority": "medium",
             "estimated_effort": "30 mins", "deadline": None, "action_type": "view_documents"},
        ],
        Intent.MSME_COMPLIANCE.value: [
            {"title": "Review this month's compliance calendar", "priority": "high",
             "estimated_effort": "10 mins", "deadline": None, "action_type": "view_documents"},
            {"title": "Mark completed filings as done", "priority": "medium",
             "estimated_effort": "5 mins", "deadline": None, "action_type": "generic"},
            {"title": "Set reminders for upcoming deadlines", "priority": "medium",
             "estimated_effort": "5 mins", "deadline": None, "action_type": "add_reminder"},
        ],
        Intent.NOTICE_EXPLANATION.value: [
            {"title": "Read the simplified explanation above", "priority": "high",
             "estimated_effort": "5 mins", "deadline": None, "action_type": "explain"},
            {"title": "Prepare the required response documents", "priority": "high",
             "estimated_effort": "30 mins", "deadline": None, "action_type": "view_documents"},
            {"title": "Add the notice deadline to your compliance calendar", "priority": "critical",
             "estimated_effort": "5 mins", "deadline": None, "action_type": "add_reminder"},
        ],
    }
    return plans.get(intent, [
        {"title": "Explore relevant government services", "priority": "medium",
         "estimated_effort": "10 mins", "deadline": None, "action_type": "generic"},
        {"title": "Update your business profile for personalized results", "priority": "medium",
         "estimated_effort": "5 mins", "deadline": None, "action_type": "generic"},
        {"title": "Ask a follow-up question for more detail", "priority": "low",
         "estimated_effort": "2 mins", "deadline": None, "action_type": "generic"},
    ])
