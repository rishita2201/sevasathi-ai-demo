"""
Local, free embedding model via sentence-transformers.
Loaded once and cached in-process - never recomputed per request.
"""
from functools import lru_cache
from typing import List

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = get_embedder()
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()


def embed_query(text: str) -> List[float]:
    return embed_texts([text])[0]
