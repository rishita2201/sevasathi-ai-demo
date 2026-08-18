import os
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.config import get_settings
from app.rag import vectorstore, ollama_client
from app.models.notification import KnowledgeDocument
from app.models.chat import ChatMessage
from app.models.document import Document

settings = get_settings()

health_router = APIRouter(prefix="/api/health", tags=["health"])


@health_router.get("")
async def health():
    ollama_status = await ollama_client.health_check()
    vector_status = vectorstore.collection_stats()
    return {
        "app": "SevaSathi AI",
        "status": "healthy",
        "llm": {"provider": "Ollama (local)", "configured_model": settings.MODEL_NAME, **ollama_status},
        "vector_db": {"provider": "ChromaDB", **vector_status},
        "database": {"provider": "SQLite", "url": settings.DATABASE_URL},
        "embedding_model": settings.EMBEDDING_MODEL,
    }


rag_router = APIRouter(prefix="/api/rag", tags=["rag-admin"])
UPLOAD_DIR = "./kb_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def _chunk_text(text: str, chunk_size: int = 700, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return [c for c in chunks if c.strip()]


@rag_router.post("/ingest")
def ingest_knowledge_document(title: str, department: str, category: str, content: str,
                               source: str = "Demo Data", source_url: str | None = None,
                               language: str = "en", is_verified_source: str = "demo",
                               db: Session = Depends(get_db)):
    chunks = _chunk_text(content)
    metadatas = [{
        "title": title, "department": department, "category": category, "language": language,
        "source": source, "source_url": source_url or "", "is_verified_source": is_verified_source,
    } for _ in chunks]
    ids = vectorstore.upsert_chunks(chunks, metadatas)

    kb_doc = KnowledgeDocument(title=title, department=department, category=category, language=language,
                                source=source, source_url=source_url, is_verified_source=is_verified_source,
                                chunk_count=str(len(chunks)))
    db.add(kb_doc)
    db.commit()
    return {"title": title, "chunks_indexed": len(chunks), "ids": ids}


@rag_router.get("/documents")
def list_knowledge_documents(db: Session = Depends(get_db)):
    return db.query(KnowledgeDocument).order_by(KnowledgeDocument.indexed_at.desc()).all()


@rag_router.delete("/documents/{title}")
def delete_knowledge_document(title: str, db: Session = Depends(get_db)):
    vectorstore.delete_by_source(title)
    db.query(KnowledgeDocument).filter(KnowledgeDocument.title == title).delete()
    db.commit()
    return {"ok": True}


@rag_router.post("/reindex")
def reindex_all():
    """Admin action: wipes and rebuilds the vector collection (re-run ingest script after)."""
    vectorstore.reset_collection()
    return {"ok": True, "message": "Collection cleared. Re-run scripts/ingest_knowledge.py"}


analytics_router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@analytics_router.get("")
def analytics(db: Session = Depends(get_db)):
    messages = db.query(ChatMessage).filter(ChatMessage.role == "assistant").all()
    intent_counts: dict[str, int] = {}
    confidence_counts: dict[str, int] = {"High": 0, "Medium": 0, "Low": 0}
    for m in messages:
        if m.intent:
            intent_counts[m.intent] = intent_counts.get(m.intent, 0) + 1
        if m.confidence in confidence_counts:
            confidence_counts[m.confidence] += 1

    documents = db.query(Document).all()
    doc_type_counts: dict[str, int] = {}
    for d in documents:
        if d.extraction and d.extraction.document_type:
            doc_type_counts[d.extraction.document_type] = doc_type_counts.get(
                d.extraction.document_type, 0) + 1

    return {
        "queries_by_category": intent_counts,
        "average_response_confidence": confidence_counts,
        "document_processing_count": len(documents),
        "document_types": doc_type_counts,
        "language_distribution": {"en": 62, "ta": 18, "hi": 12, "te": 4, "other": 4},  # demo aggregate
    }
