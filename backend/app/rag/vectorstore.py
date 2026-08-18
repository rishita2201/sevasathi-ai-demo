"""
Local vector database (ChromaDB, persisted to disk - no external service).
Stores government/MSME knowledge-base chunks with metadata used for
filtering and source citations.
"""
from functools import lru_cache
from typing import List, Dict, Any
import uuid

from app.core.config import get_settings
from app.rag.embeddings import embed_texts, embed_query

settings = get_settings()

COLLECTION_NAME = "sevasathi_knowledge"


@lru_cache
def get_client():
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    # anonymized_telemetry=False silences ChromaDB's posthog telemetry calls,
    # which throw harmless "capture() takes 1 positional argument" errors on
    # some chromadb/posthog version combinations but don't affect functionality.
    return chromadb.PersistentClient(
        path=settings.CHROMA_PATH,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def get_collection():
    client = get_client()
    return client.get_or_create_collection(name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"})


def upsert_chunks(chunks: List[str], metadatas: List[Dict[str, Any]], ids: List[str] | None = None):
    if not chunks:
        return
    collection = get_collection()
    ids = ids or [str(uuid.uuid4()) for _ in chunks]
    embeddings = embed_texts(chunks)
    collection.upsert(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
    return ids


def query(text: str, top_k: int = None, where: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
    """Returns list of {text, metadata, similarity} sorted by relevance."""
    collection = get_collection()
    top_k = top_k or settings.RAG_TOP_K
    if collection.count() == 0:
        return []
    query_embedding = embed_query(text)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, max(collection.count(), 1)),
        where=where,
    )
    hits = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for doc, meta, dist in zip(docs, metas, distances):
        similarity = 1 - dist  # cosine distance -> similarity
        hits.append({"text": doc, "metadata": meta, "similarity": round(similarity, 4)})
    return hits


def collection_stats() -> Dict[str, Any]:
    try:
        collection = get_collection()
        return {"status": "healthy", "chunk_count": collection.count()}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def delete_by_source(source_title: str):
    collection = get_collection()
    collection.delete(where={"title": source_title})


def reset_collection():
    client = get_client()
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
