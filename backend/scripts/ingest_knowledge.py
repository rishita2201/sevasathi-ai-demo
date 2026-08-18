"""
Ingests all knowledge-base JSON documents (data/government/*.json plus any
future data/schemes|compliance knowledge files) into the local ChromaDB
vector store, and records metadata rows in the knowledge_documents table.

Run:  python scripts/ingest_knowledge.py
Safe to re-run - resets the collection first for a clean, deterministic index.
"""
import os
import sys
import json
import glob

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database.session import SessionLocal, Base, engine
from app.models import *  # noqa
from app.rag import vectorstore

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return [c for c in chunks if c.strip()]


def ingest():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("Resetting vector collection for a clean rebuild...")
    vectorstore.reset_collection()
    db.query(KnowledgeDocument).delete()
    db.commit()

    knowledge_files = glob.glob(os.path.join(DATA_DIR, "government", "knowledge_base*.json"))
    total_chunks = 0
    total_docs = 0

    for filepath in knowledge_files:
        with open(filepath, "r", encoding="utf-8") as f:
            documents = json.load(f)

        for doc in documents:
            chunks = chunk_text(doc["content"])
            metadatas = [{
                "title": doc["title"], "department": doc["department"], "category": doc["category"],
                "language": doc.get("language", "en"), "source": doc["source"],
                "source_url": doc.get("source_url") or "", "is_verified_source": doc.get("is_verified_source", "demo"),
            } for _ in chunks]
            vectorstore.upsert_chunks(chunks, metadatas)

            db.add(KnowledgeDocument(
                title=doc["title"], department=doc["department"], category=doc["category"],
                language=doc.get("language", "en"), source=doc["source"], source_url=doc.get("source_url"),
                is_verified_source=doc.get("is_verified_source", "demo"), chunk_count=str(len(chunks)),
                file_path=filepath,
            ))
            total_chunks += len(chunks)
            total_docs += 1
            print(f"  Indexed: {doc['title']} ({len(chunks)} chunks, lang={doc.get('language', 'en')})")

    db.commit()
    db.close()
    print(f"\nIngestion complete: {total_docs} documents, {total_chunks} chunks indexed into ChromaDB.")


if __name__ == "__main__":
    ingest()
