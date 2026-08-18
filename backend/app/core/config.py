"""
Central configuration. All model/DB/vector-store settings are environment
driven so the LLM (Ollama model), embedding model, and database can be
swapped without touching application code (see PROJECT PRINCIPLE below).

PROJECT PRINCIPLE:
    LLM is used for language understanding, explanation, summarization,
    translation and RAG answer generation. Deterministic Python code is
    used for anything safety/business-critical: deadline math, risk
    scoring, auth, validation, and DB operations.
"""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "SevaSathi AI"
    APP_ENV: str = "development"
    SECRET_KEY: str = "change-this-demo-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # LLM (Ollama - local & free, no API key)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    MODEL_NAME: str = "qwen2.5:7b"
    FALLBACK_MODELS: str = "llama3.2,mistral,gemma"
    LLM_TIMEOUT_SECONDS: float = 90.0

    # Embeddings / RAG
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    CHROMA_PATH: str = "./data/chroma"
    RAG_TOP_K: int = 4
    RAG_MIN_SIMILARITY: float = 0.28  # below this -> "could not verify" fallback

    # DB
    DATABASE_URL: str = "sqlite:///./sevasathi.db"

    # Uploads
    MAX_UPLOAD_MB: int = 15
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = [".pdf", ".docx", ".jpg", ".jpeg", ".png"]

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def fallback_model_list(self) -> List[str]:
        return [m.strip() for m in self.FALLBACK_MODELS.split(",") if m.strip()]

    SUPPORTED_LANGUAGES: dict = {
        "en": "English", "hi": "हिन्दी", "ta": "தமிழ்", "te": "తెలుగు",
        "kn": "ಕನ್ನಡ", "ml": "മലയാളം", "bn": "বাংলা", "mr": "मराठी",
    }


@lru_cache
def get_settings() -> "Settings":
    return Settings()
