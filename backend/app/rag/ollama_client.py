"""
Thin wrapper around the local Ollama REST API (http://localhost:11434).
No API key required - this is a fully local/free LLM runtime.

If Ollama is not running, or the configured model is not pulled, the
application must NOT crash - it should degrade gracefully so the rest of
the demo (retrieval, structured UI, compliance engine) still works.
"""
import json
import httpx
from typing import AsyncGenerator, Optional

from app.core.config import get_settings

settings = get_settings()


class OllamaUnavailableError(Exception):
    pass


async def _pick_available_model(client: httpx.AsyncClient) -> str:
    """Return configured model if pulled, else first available fallback."""
    try:
        resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
        resp.raise_for_status()
        available = {m["name"].split(":")[0] for m in resp.json().get("models", [])}
    except Exception as exc:  # Ollama not running / unreachable
        raise OllamaUnavailableError(str(exc))

    candidates = [settings.MODEL_NAME] + settings.fallback_model_list
    for candidate in candidates:
        base = candidate.split(":")[0]
        if base in available:
            return candidate
    if available:
        return next(iter(available))
    raise OllamaUnavailableError("No models are pulled in Ollama. Run: ollama pull qwen2.5:7b")


async def generate(prompt: str, system: Optional[str] = None, temperature: float = 0.3) -> str:
    """Non-streaming generation. Raises OllamaUnavailableError if Ollama is down."""
    async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
        model = await _pick_available_model(client)
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system or "",
            "stream": False,
            "options": {"temperature": temperature},
        }
        resp = await client.post(f"{settings.OLLAMA_BASE_URL}/api/generate", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("response", "").strip()


async def generate_stream(prompt: str, system: Optional[str] = None,
                           temperature: float = 0.3) -> AsyncGenerator[str, None]:
    """Streaming generation - yields text chunks as they arrive."""
    async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT_SECONDS) as client:
        model = await _pick_available_model(client)
        payload = {
            "model": model,
            "prompt": prompt,
            "system": system or "",
            "stream": True,
            "options": {"temperature": temperature},
        }
        async with client.stream("POST", f"{settings.OLLAMA_BASE_URL}/api/generate", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                if chunk.get("response"):
                    yield chunk["response"]
                if chunk.get("done"):
                    break


async def health_check() -> dict:
    try:
        async with httpx.AsyncClient(timeout=4) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            resp.raise_for_status()
            models = [m["name"] for m in resp.json().get("models", [])]
            return {"status": "healthy", "reachable": True, "models_available": models}
    except Exception as exc:
        return {"status": "unreachable", "reachable": False, "error": str(exc)}
